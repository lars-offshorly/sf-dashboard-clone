from celery import Celery  # type: ignore
from celery.schedules import crontab  # type: ignore
from celery.signals import task_prerun, task_postrun  # type: ignore

from core.conf import settings, current_tenant_schema
from core.util.datetime import now
from core.util.tenant_utils import TenantTask


def get_schema_name_from_task(task, kwargs):
    # In some cases (like Redis broker) headers are merged with `task.request`.
    if task.request.headers and "_schema_name" in task.request.headers:
        return task.request.headers.get("_schema_name")
    return task.request.get("_schema_name")


def switch_schema(task, kwargs, **kw):
    current_schema = current_tenant_schema.get()

    setattr(task, "_old_schema", current_schema)

    task_schema = get_schema_name_from_task(task, kwargs) or current_schema

    if current_schema == task_schema:
        return

    current_tenant_schema.set(task_schema)


def restore_schema(task, **kwargs):
    current_schema = current_tenant_schema.get()

    task_schema = settings.PUBLIC_SCHEMA_NAME
    if hasattr(task, "_old_schema"):
        task_schema = task._old_schema

    if current_schema == task_schema:
        return

    current_tenant_schema.set(task_schema)


task_prerun.connect(switch_schema, sender=None, dispatch_uid="switch_schema")

task_postrun.connect(restore_schema, sender=None, dispatch_uid="restore_schema")


class TenantCelery(Celery):
    task_cls = "core.util.tenant_utils:TenantTask"

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("task_cls", self.task_cls)
        super().__init__(*args, **kwargs)

    def create_task_cls(self):
        return self.subclass_with_self(
            self.task_cls,
            abstract=True,
            name="TenantTask",
            attribute="_app",
        )

    def send_task(self, name, args=None, kwargs=None, **options):
        options["headers"] = TenantTask.headers_with_schema(
            options.get("headers") or {}
        )
        return super().send_task(name, args=args, kwargs=kwargs, **options)


app = TenantCelery(settings.PROJECT_NAME, include=["core.tasks"], task_cls=TenantTask)
app.config_from_object(settings, namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "update_leaderboards": {
        "task": "core.tasks.update_leaderboards",
        "schedule": crontab(minute=0, hour=0, nowfun=now),
        "options": {
            "expires": 60 * 60 * 5,
        },
    },
}
