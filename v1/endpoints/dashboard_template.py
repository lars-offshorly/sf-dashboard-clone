from typing import Dict

from fastapi import APIRouter, BackgroundTasks, Depends

from core.dto.base.dto import BulkDeleteDto
from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.dashboard_template import (
    DashboardTemplateRequestDto,
    FilterDashboardTemplateDto,
    UpdateDashboardTemplateDto,
    UseDashboardTemplateModuleDto,
    BulkUpdateDashboardTemplateDto,
)
from core.dto.response.dashboard import DashboardResponseDto
from core.dto.response.dashboard_template import DashboardTemplateResponseDto
from core.security.auth import is_authenticated
from core.security.permissions import is_dashboard_template_owner, has_permission
from core.services.background_tasks.copy_dashboard_template_to_dashboard import (
    use_dashboard_templates,
)
from core.services.dashboard import DashboardService, get_dashboard_service
from core.services.dashboard_template import (
    DashboardTemplateService,
    get_dashboard_template_service,
)
from core.util.permissions import get_user_permissions

router = APIRouter(tags=["dashboard_template"])


@router.get("/dashboard_templates/")
def get_dashboard_templates(
    user: User = Depends(is_authenticated),
    filter_query: FilterDashboardTemplateDto = Depends(),
    service: DashboardTemplateService = Depends(get_dashboard_template_service),
) -> PaginatedResponse[DashboardTemplateResponseDto]:  # type: ignore
    filter_query.scope__overlaps = get_user_permissions(user)
    return service.get_list(filter_query)


@router.post("/dashboard_templates/")
def create_dashboard_template(
    dashboard_template: DashboardTemplateRequestDto,
    service: DashboardTemplateService = Depends(get_dashboard_template_service),
    user: User = Depends(is_authenticated),
) -> DashboardTemplateResponseDto:
    dashboard_template.created_by = user.id
    return service.add(dashboard_template)


@router.delete("/dashboard_templates/bulk_delete/")
def bulk_delete_dashboard_templates(
    dashboard_templates: BulkDeleteDto,
    service: DashboardTemplateService = Depends(get_dashboard_template_service),
    can_edit_organization: bool = Depends(has_permission("Edit", "Organization")),
) -> dict[str, str]:
    service.bulk_delete(dashboard_templates.ids)
    return {"message": "Successfully deleted!"}


@router.patch("/dashboard_templates/bulk_update/")
def bulk_update_dashboard_templates(
    dashboard_templates: list[BulkUpdateDashboardTemplateDto],
    service: DashboardTemplateService = Depends(get_dashboard_template_service),
    user: User = Depends(is_authenticated),
    can_edit_organization: bool = Depends(has_permission("Edit", "Organization")),
) -> dict[str, str]:
    for dashboard_template in dashboard_templates:
        dashboard_template.updated_by = user.id
    service.bulk_update(dashboard_templates)
    return {"message": "Successfully updated!"}


@router.get("/dashboard_templates/{pk}/")
def get_dashboard_template(
    pk: int,
    service: DashboardTemplateService = Depends(get_dashboard_template_service),
) -> DashboardTemplateResponseDto:
    return service.get_by_id(pk)


@router.patch("/dashboard_templates/{pk}/")
def update_dashboard_template(
    pk: int,
    dashboard_template: UpdateDashboardTemplateDto,
    service: DashboardTemplateService = Depends(get_dashboard_template_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_dashboard_template_owner),
) -> DashboardTemplateResponseDto:
    dashboard_template.updated_by = user.id
    return service.patch(pk, dashboard_template)


@router.delete("/dashboard_templates/{pk}/")
def delete_dashboard_template(
    pk: int,
    service: DashboardTemplateService = Depends(get_dashboard_template_service),
    is_owner: bool = Depends(is_dashboard_template_owner),
) -> Dict[str, str]:
    service.remove_by_id(pk)
    return {"message": "Successfully deleted!"}


@router.post("/dashboard_templates/{pk}/use/")
def use_dashboard_template(
    pk: int,
    schema: UseDashboardTemplateModuleDto,
    background_tasks: BackgroundTasks,
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
) -> DashboardResponseDto:  # type: ignore
    dashboard = service.use_dashboard_template(pk, user.id, schema.module)
    background_tasks.add_task(use_dashboard_templates, user.id, service, dashboard)
    return dashboard
