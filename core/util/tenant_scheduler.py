import contextlib
import copy
import logging
from typing import Any, Generator

from celery.beat import ScheduleEntry, Scheduler  # type: ignore

from core.conf import current_tenant_schema, settings
from core.models.commons.database import get_session
from core.util.tenant_utils import get_tenant_model

logger = logging.getLogger(__name__)


class TenantAwareScheduleEntry(ScheduleEntry):
    def __init__(self, *args, **kwargs):
        if args and len(args) == 9:
            # Unpickled from database. Drop unused tenant_schemas field.
            args = args[:-1]
        else:
            # Initialized from code. Drop unused tenant_schemas field.
            kwargs.pop("tenant_schemas", None)

        super().__init__(*args, **kwargs)

    def __reduce__(self):
        """Needed for Pickle serialization"""
        return self.__class__, (
            self.name,
            self.task,
            self.last_run_at,
            self.total_run_count,
            self.schedule,
            self.args,
            self.kwargs,
            self.options,
        )


class TenantAwareSchedulerMixin:
    def get_tenants(cls):
        with get_session() as session:
            with session.schema_context(settings.PUBLIC_SCHEMA_NAME):
                tenants = (
                    session.query(get_tenant_model())
                    .filter(get_tenant_model().ready.is_(True))
                    .all()
                )
        return tenants

    def _tenant_aware_beat_schedule_to_dict(self, beat_schedule):
        result = {}
        for name, entry in copy.deepcopy(beat_schedule).items():
            tenant_schemas = entry.pop("tenant_schemas", None)
            if tenant_schemas is None:
                schema_name = "__all_tenants_only__"
                entry.setdefault("options", {}).setdefault("headers", {})[
                    "_all_tenants_only"
                ] = True
                result[f"{name}@{schema_name}"] = entry
            else:
                for schema_name in tenant_schemas:
                    entry.setdefault("options", {}).setdefault("headers", {})[
                        "_schema_name"
                    ] = schema_name
                    result[f"{name}@{schema_name}"] = copy.deepcopy(entry)

        return result

    @contextlib.contextmanager
    def switched_schema(self, schema_name: str) -> Generator[None, None, None]:
        original_schema = current_tenant_schema.get()
        current_tenant_schema.set(schema_name)
        try:
            yield
        finally:
            current_tenant_schema.set(original_schema)

    def apply_entry(self, entry: ScheduleEntry, producer: Any | None = None) -> None:
        schemas = self._get_schemas_for_entry(entry)
        logger.info(
            "TenantAwareScheduler: Sending due task %s (%s) to %d tenants",
            entry.name,
            entry.task,
            len(schemas),
        )

        for schema in schemas:
            options_copy = copy.deepcopy(entry.options)
            options_copy.setdefault("headers", {})["_schema_name"] = schema
            options_copy["headers"].pop("_all_tenants_only", None)

            with self.switched_schema(schema):
                logger.info(
                    "Sending due task %s (%s) to tenant %s",
                    entry.name,
                    entry.task,
                    schema,
                )
                original_options = entry.options
                try:
                    entry.options = options_copy
                    result = self.apply_async(entry, producer=producer, advance=False)  # type: ignore
                except Exception as exc:  # pylint:disable=broad-exception-caught
                    logger.exception(exc)
                else:
                    logger.debug("%s sent. id->%s", entry.task, result.id)
                finally:
                    entry.options = original_options

    def _get_schemas_for_entry(self, entry):
        tenants = self.get_tenants()
        send_to_all_tenants = entry.options.setdefault("headers", {}).get(
            "_all_tenants_only"
        )
        if send_to_all_tenants:
            return [t.schema_name for t in tenants]
        schema_name = entry.options.get("headers", {}).get("_schema_name")
        if schema_name:
            return [t.schema_name for t in tenants if t.schema_name == schema_name]
        return []


class TenantAwareScheduler(TenantAwareSchedulerMixin, Scheduler):
    Entry = TenantAwareScheduleEntry

    def merge_inplace(self, b: dict[str, object]) -> None:
        return super().merge_inplace(self._tenant_aware_beat_schedule_to_dict(b))
