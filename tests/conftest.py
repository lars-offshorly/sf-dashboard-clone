import pytest
import fakeredis
from sqlalchemy import create_engine, text, event
from sqlalchemy.exc import ProgrammingError
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from core.conf import settings, current_tenant_schema
from core.commands.templates import migrate
from core.dto.common.user import User
from core.models.commons.database import Base, get_db
from core.util.tenant_utils import TenantSession, _quote_identifier
from main import app

TEST_DATABASE_URL = (settings.DATABASE_URL or "") + "_test"


def _drop_non_system_schemas(engine) -> None:
    with engine.connect() as connection:
        schemas = connection.execute(
            text(
                """
                SELECT nspname
                FROM pg_namespace
                WHERE nspname NOT IN ('public', 'information_schema', 'pg_catalog', 'pg_toast')
                    AND nspname NOT LIKE 'pg_temp_%'
                    AND nspname NOT LIKE 'pg_toast_temp_%'
                """
            )
        ).scalars()

        for schema_name in schemas:
            connection.execute(
                text(
                    f"DROP SCHEMA IF EXISTS {_quote_identifier(connection, schema_name)} CASCADE"
                )
            )

        connection.commit()


@pytest.fixture(scope="session")
def engine():
    engine = create_engine(settings.DATABASE_URL)
    connection = engine.connect()
    connection.execute(text("commit"))
    test_database_name = TEST_DATABASE_URL.rsplit("/", maxsplit=1)[-1]

    try:
        connection.execute(text(f"CREATE DATABASE {test_database_name}"))
    except ProgrammingError as e:
        if "already exists" in str(e):
            pass
        else:
            raise

    test_engine = create_engine(TEST_DATABASE_URL)
    yield test_engine

    engine.dispose()
    connection.execute(text(f"DROP DATABASE {test_database_name} WITH (FORCE)"))
    connection.close()
    engine.dispose()


@pytest.fixture(scope="function")
def tables(engine):
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session(engine, tables):
    SessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=engine, class_=TenantSession
    )
    session = SessionLocal()
    try:
        session.next_schema(current_tenant_schema.get())
        yield session
    finally:
        session.close()
        _drop_non_system_schemas(engine)
        engine.dispose()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def auth(monkeypatch):
    def inner(user: User):
        async def auth_override(none=None):
            return user

        monkeypatch.setattr("core.security.auth.DashboardAuth.__call__", auth_override)

        return user

    return inner


@pytest.fixture
def user():
    return User(
        id=1,
        role="Admin",
        is_authenticated=True,
        is_email_confirmed=True,
        role_permissions={},
        token="",
        organization_id=1,
    )


@pytest.fixture()
def user_client(client, auth, user):
    auth(user)
    client.user = user
    yield client


@pytest.fixture()
def organization_admin_client(client, auth):
    user = User(
        id=1,
        role="Admin",
        is_authenticated=True,
        is_email_confirmed=True,
        role_permissions={"Edit Organization": "Self"},
        token="",
        organization_id=1,
    )
    auth(user)
    client.user = user
    yield client


@pytest.fixture()
def migrate_templates(db_session):
    migrate(session=db_session)


@pytest.fixture(scope="function", autouse=True)
def fake_redis(monkeypatch):
    monkeypatch.setattr("core.util.redis_cache.cache", fakeredis.FakeRedis())
