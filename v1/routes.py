from fastapi import APIRouter, Depends

from core.security.auth import auth_schema
from v1.endpoints.bonus_trigger import router as bonus_trigger_router
from v1.endpoints.category import router as category_router
from v1.endpoints.dashboard import router as dashboard_router
from v1.endpoints.dashboard_template import router as dashboard_template_endpoints
from v1.endpoints.dashboard_user import router as dashboard_user_router
from v1.endpoints.data_source import router as data_source_router
from v1.endpoints.dataset import router as dataset_router
from v1.endpoints.filter_field import router as filter_field_router
from v1.endpoints.folder import router as folder_router
from v1.endpoints.migrate import router as migrate_router
from v1.endpoints.parameter import router as parameter_router
from v1.endpoints.salesforce import router as salesforce_router
from v1.endpoints.user_settings import router as user_settings_router
from v1.endpoints.widget import router as widget_router
from v1.endpoints.widget_category import router as widget_category_router
from v1.endpoints.widget_formula import router as formula_router
from v1.endpoints.widget_template import router as widget_template_router
from v1.endpoints.widget_type import router as widget_type_router
from v1.endpoints.integration_credentials import (
    router as integration_credentials_router,
)
from v1.endpoints.edit_session import router as edit_session_router
from v1.endpoints.auto_accept import router as auto_accept_router
from v1.endpoints.task_status import router as task_status_router
from v1.endpoints.settings import router as settings_router

routers = APIRouter()
router_list = [
    folder_router,
    dashboard_router,
    dashboard_template_endpoints,
    category_router,
    dashboard_user_router,
    widget_type_router,
    widget_router,
    dataset_router,
    data_source_router,
    filter_field_router,
    parameter_router,
    formula_router,
    widget_category_router,
    user_settings_router,
    widget_template_router,
    migrate_router,
    integration_credentials_router,
    edit_session_router,
    bonus_trigger_router,
    auto_accept_router,
    task_status_router,
    settings_router,
]

for router in router_list:
    # router.tags = routers.tags.append("v1")
    routers.include_router(router, dependencies=[Depends(auth_schema)])

routers.include_router(salesforce_router)


@routers.get("/healthcheck/", tags=["healthcheck"])
def healthcheck() -> str:
    return "OK"
