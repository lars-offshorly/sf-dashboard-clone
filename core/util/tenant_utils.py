import collections
import contextlib
import copy
import logging
from typing import Any, Iterator

from alembic import command
from alembic.config import Config
from celery import Task  # type: ignore

from sqlalchemy import event, false, text, Connection
from sqlalchemy.orm import Mapped, mapped_column, Session

from core.dto.common.organization import Organization as OrganizationDto
from core.exceptions import OrganizationNotFoundError
from core.util import redis_cache
from core.conf import current_tenant_schema, settings

logger = logging.getLogger(__name__)

TENANT_CACHE_KEY = "dashboards_organization_{key}_{value}"


class TenantMixin:
    __abstract__ = True

    schema_name: Mapped[str] = mapped_column(unique=True)
    ready: Mapped[bool] = mapped_column(default=False, server_default=false())


class TenantTask(Task):
    abstract = True
    schema_name = settings.PUBLIC_SCHEMA_NAME

    def apply(
        self, args=None, kwargs=None, *arg, **kw
    ):  # pylint:disable=keyword-arg-before-vararg
        kw["headers"] = self.headers_with_schema(kw.get("headers") or {})
        return super().apply(args, kwargs, *arg, **kw)

    @classmethod
    def headers_with_schema(
        cls, headers: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        if headers and "_schema_name" in headers:
            return headers

        headers = copy.deepcopy(headers) if headers else {}
        headers["_schema_name"] = current_tenant_schema.get()
        return headers


class TenantSession(Session):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._schema_stack = collections.deque([])

        @event.listens_for(self, "after_begin")
        def on_commit_restore_search_path(session, transaction, connection):
            # Restore search_path on every new connection/transaction, including
            # 'public', to prevent stale search_path from pooled connections
            # (e.g. from alembic migrations) leaking into unrelated queries.
            if session._schema_stack:
                schema = session._schema_stack[-1]
                quoted = _quote_identifier(connection, schema)
                connection.execute(text(f"SET search_path TO {quoted}, pg_catalog"))
                current_tenant_schema.set(schema)

    def next_schema(self, schema_name: str) -> None:
        if self._schema_stack and self._schema_stack[-1] == schema_name:
            return
        set_search_path(self, schema_name)
        self._schema_stack.append(schema_name)

    def prev_schema(self) -> None:
        if len(self._schema_stack) <= 1:
            raise ValueError("Cannot pop schema - already at base schema")
        set_search_path(self, self._schema_stack[-2])
        self._schema_stack.pop()

    @property
    def current_schema(self) -> str:
        return self._schema_stack[-1]

    @contextlib.contextmanager
    def schema_context(self, schema_name: str) -> Iterator["TenantSession"]:
        len_until_switch = len(self._schema_stack)
        self.next_schema(schema_name)
        switched = len_until_switch != len(self._schema_stack)
        try:
            yield self
        except Exception:
            if switched:
                self.__restore_schema()
            raise
        if switched:
            self.prev_schema()

    @contextlib.contextmanager
    def tenant_context(self, tenant: TenantMixin) -> Iterator["TenantSession"]:
        len_until_switch = len(self._schema_stack)
        self.next_schema(tenant.schema_name)
        switched = len_until_switch != len(self._schema_stack)
        try:
            yield self
        except Exception:
            if switched:
                self.__restore_schema()
            raise
        if switched:
            self.prev_schema()

    def __restore_schema(self):
        # fallback to restore 'current_tenant_schema' if session was broken and set_search_path can not be executed.
        self._schema_stack.pop()
        current_tenant_schema.set(self._schema_stack[-1])


def get_cached_organization(
    db: TenantSession,
    id_: int | None = None,
    schema_name: str | None = None,
    slug: str | None = None,
) -> OrganizationDto:
    key, value = (
        ("id", id_)
        if id_
        else ("schema_name", schema_name)
        if schema_name
        else ("slug", slug)
    )
    if not value:
        raise ValueError("Either id or schema_name or slug must be provided")

    organization_cache = redis_cache.cache.get(
        TENANT_CACHE_KEY.format(key=key, value=value)
    )

    tenant_model = get_tenant_model()
    if not organization_cache:
        with db.schema_context(settings.PUBLIC_SCHEMA_NAME):
            organization = (
                db.query(tenant_model)
                .filter(
                    getattr(tenant_model, key) == value,
                    tenant_model.ready.is_(True),
                )
                .first()
            )

        if not organization:
            raise OrganizationNotFoundError

        organization_cache = OrganizationDto.from_orm(organization).json()
        redis_cache.cache.set(
            TENANT_CACHE_KEY.format(key=key, value=value), organization_cache, ex=3600
        )

    return OrganizationDto.parse_raw(organization_cache)


def set_search_path(session: Session, schema_name: str) -> None:
    session.execute(
        text(
            f"SET search_path TO {_quote_identifier(session.connection(), schema_name)}, pg_catalog"
        )
    )
    current_tenant_schema.set(schema_name)


def schema_exists(connection: Connection, schema_name: str) -> bool:
    stmt = "SELECT EXISTS(SELECT 1 FROM pg_catalog.pg_namespace WHERE LOWER(nspname) = LOWER(:schema_name))"
    exists = connection.execute(
        text(stmt),
        {"schema_name": schema_name},
    )
    return exists.scalar()  # type: ignore


def create_tenant_schema(tenant: TenantMixin, session: TenantSession) -> None:
    with Session(bind=session.get_bind()) as migrations_session:
        connection = migrations_session.connection()
        current_schema = _get_connection_schema(connection)
        if current_schema != settings.PUBLIC_SCHEMA_NAME:
            raise RuntimeError(
                f"{tenant.__class__} created outside the {settings.PUBLIC_SCHEMA_NAME} schema. "
                f"Skipping schema creation."
            )
        _provision_schema(connection, tenant.schema_name)


def _provision_schema(
    connection: Connection,
    schema_name: str,
) -> None:
    if schema_exists(connection, schema_name):
        raise ValueError(f"Tenant with schema_name '{schema_name}' already exists.")

    _create_schema(connection, schema_name)

    try:
        _migrate_schema(connection, schema_name)
    except Exception as exc:
        logger.error(
            "Migrations for schema_name '%s' failed.", schema_name, exc_info=exc
        )
        connection.rollback()
        _drop_schema(connection, schema_name)
        raise


def _get_connection_schema(connection: Connection) -> str:
    return connection.execute(text("SELECT current_schema()")).scalar()  # type: ignore


def _create_schema(connection: Connection, schema_name: str) -> None:
    schema_name = _quote_identifier(connection, schema_name)
    connection.execute(text(f"CREATE SCHEMA {schema_name}"))
    connection.commit()


def _drop_schema(connection: Connection, schema_name: str) -> None:
    schema_name = _quote_identifier(connection, schema_name)
    connection.execute(text(f"DROP SCHEMA IF EXISTS {schema_name} CASCADE"))
    connection.commit()


def _quote_identifier(connection: Connection, identifier: str) -> str:
    return connection.dialect.identifier_preparer.quote_identifier(identifier)


def _migrate_schema(connection: Connection, schema_name: str) -> None:
    with connection.engine.connect() as migrations_connection:
        _run_alembic_migrations(
            schema_name=schema_name,
            database_url=migrations_connection.engine.url.render_as_string(
                hide_password=False
            ),
        )


def get_tenant_model():
    from core.models import Organization  # pylint: disable=cyclic-import

    return Organization


def _run_alembic_migrations(schema_name: str, database_url: str) -> None:
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("search_path", schema_name)
    alembic_cfg.set_main_option("tenant_url", database_url)
    command.upgrade(alembic_cfg, "head")
