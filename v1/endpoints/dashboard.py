from typing import Dict

from fastapi import APIRouter, BackgroundTasks, Depends

from core.dto.base.dto import BulkDeleteDto
from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.dashboard import (
    ChangePositionDto,
    DashboardRequestDto,
    FilterDashboardDto,
    MakeDashboardTemplateDto,
    ShareDashboardDto,
    UpdateDashboardDto,
    BindIntegrationCredentialsDto,
)
from core.dto.request.dashboard_activity import FilterDashboardActivity
from core.dto.request.dashboard_user import (
    ChangeDashboardUserStatusDto,
    ChangeUserRoleDto,
    FilterDashboardUser,
)
from core.dto.response.dashboard import DashboardResponseDto
from core.dto.response.dashboard_activity import DashboardActivityResponseDto
from core.dto.response.dashboard_template import DashboardTemplateResponseDto
from core.dto.response.dashboard_user import DashboardUserResponseDto
from core.security.auth import is_authenticated
from core.security.permissions import (
    can_view_dashboard,
    is_dashboard_folder_owner,
    is_dashboard_owner,
    is_dashboard_owner_or_shared,
    is_invited_user,
    is_shared_dashboard,
    is_edit_session_dashboard_editor,
    is_dashboard_owner_or_member,
)
from core.services.background_tasks.copy_dashboard_to_dashboard_template import (
    copy_dashboard_to_dashboard_template,
)
from core.services.background_tasks.duplicate_dashboard import (
    duplicate_dashboard_widgets,
)
from core.services.background_tasks.share_dashboard import (
    publish_dashboard_shared_to_sns,
)
from core.services.dashboard import DashboardService, get_dashboard_service
from core.services.dashboard_user import (
    DashboardUserService,
    get_dashboard_user_service,
)

router = APIRouter(tags=["dashboard"])


@router.get("/dashboards/")
def get_dashboards(
    filter_query: FilterDashboardDto = Depends(),
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
) -> PaginatedResponse[DashboardResponseDto]:  # type: ignore
    filter_query.user_id = user.id
    return service.get_list(
        filter_query, eager=True, user_permissions=user.role_permissions
    )


@router.post("/dashboards/")
def create_dashboard(
    dashboard: DashboardRequestDto,
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
    is_dashboard_folder_owner: bool = Depends(is_dashboard_folder_owner),
) -> DashboardResponseDto:
    dashboard.created_by = user.id
    return service.add_with_user(dashboard, user_permissions=user.role_permissions)


@router.get("/dashboards/{pk}/")
def get_dashboard(
    pk: int,
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
    can_view_dashboard: bool = Depends(can_view_dashboard),
) -> DashboardResponseDto:
    return service.get_by_id(pk, user.id)


@router.patch("/dashboards/{pk}/")
def update_dashboard(
    pk: int,
    dashboard: UpdateDashboardDto,
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
) -> DashboardResponseDto:
    dashboard.updated_by = user.id
    # TODO: add a separate endpoint to make dashboard user favorite, default and auto_update?
    if (
        dashboard.is_default is not None
        or dashboard.is_favorite is not None
        or dashboard.auto_update is not None
    ):
        is_dashboard_owner_or_shared(pk, user, service)
        service.update_dashboard_user(pk, dashboard, user.id)
        return service.get_by_id(pk, user.id)

    is_dashboard_owner_or_member(pk, user, service)
    is_edit_session_dashboard_editor(pk, user, service)
    return service.update(pk, dashboard, user.id)


@router.delete("/dashboards/")
def delete_dashboards(
    dashboards: BulkDeleteDto,
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
) -> Dict[str, str]:
    service.delete_dashboards(dashboards.ids, user)
    return {"message": "Successfully deleted!"}


@router.delete("/dashboards/{pk}/")
def delete_dashboard(
    pk: int,
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_dashboard_owner_or_shared),
) -> Dict[str, str]:
    service.delete_dashboards([pk], user)
    return {"message": "Successfully deleted!"}


@router.post("/dashboards/{pk}/share/")
def share_dashboard(
    pk: int,
    shared_to: ShareDashboardDto,
    background_tasks: BackgroundTasks,
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_dashboard_owner),
) -> DashboardResponseDto:
    return service.share(pk, shared_to, user.id, background_tasks)


@router.post("/dashboards/{pk}/copy/")
def copy_dashboard(
    pk: int,
    background_tasks: BackgroundTasks,
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
    is_shared: bool = Depends(is_shared_dashboard),
) -> DashboardResponseDto:
    new_dashboard = service.copy(pk, user)
    background_tasks.add_task(
        duplicate_dashboard_widgets, service, pk, new_dashboard.id, user.id
    )
    return new_dashboard


@router.post("/dashboards/{pk}/duplicate/")
def duplicate_dashboard(
    pk: int,
    background_tasks: BackgroundTasks,
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_dashboard_owner),
) -> DashboardResponseDto:
    new_dashboard = service.copy(pk, user=user, for_duplicating=True)
    background_tasks.add_task(
        duplicate_dashboard_widgets, service, pk, new_dashboard.id, user.id
    )
    return new_dashboard


@router.post("/dashboards/{pk}/accept/")
def accept_dashboard(
    pk: int,
    status: ChangeDashboardUserStatusDto,
    background_tasks: BackgroundTasks,
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
    is_invited: bool = Depends(is_invited_user),
) -> DashboardResponseDto:
    dashboard = service.accept_or_decline(pk, status, user.id)
    background_tasks.add_task(
        publish_dashboard_shared_to_sns,
        pk,
        [{"user_id": user.id, "status": status.status}],
    )
    return dashboard


@router.patch("/dashboards/{pk}/stop-sharing/")
def stop_sharing(
    pk: int,
    background_tasks: BackgroundTasks,
    service: DashboardService = Depends(get_dashboard_service),
    is_owner: bool = Depends(is_dashboard_owner),
    user: User = Depends(is_authenticated),
):
    service.stop_sharing(pk, user.id, background_tasks)
    return {"message": "Sharing successfully stopped"}


@router.get("/dashboards/{pk}/users/")
def get_dashboard_users(
    pk: int,
    filter_query: FilterDashboardUser = Depends(),
    service: DashboardService = Depends(get_dashboard_service),
    is_owner_or_shared: bool = Depends(is_dashboard_owner_or_shared),
) -> PaginatedResponse[DashboardUserResponseDto]:  # type: ignore
    return service.get_dashboard_users(pk, filter_query)


@router.get("/dashboards/{pk}/activities/")
def get_dashboard_activities(
    pk: int,
    filter_query: FilterDashboardActivity = Depends(),
    service: DashboardService = Depends(get_dashboard_service),
    is_owner_or_shared: bool = Depends(is_dashboard_owner_or_shared),
) -> PaginatedResponse[DashboardActivityResponseDto]:  # type: ignore
    return service.get_dashboard_activities(pk, filter_query)


@router.patch("/dashboards/{pk}/change-user-role/")
def change_user_role(
    pk: int,
    schema: ChangeUserRoleDto,
    service: DashboardService = Depends(get_dashboard_service),
    is_owner: bool = Depends(is_dashboard_owner),
) -> DashboardUserResponseDto:
    return service.change_dashboard_user_role(pk, schema)


@router.patch("/dashboards/{pk}/bind-integration-credentials/")
def bind_integration_credentials(
    pk: int,
    schema: BindIntegrationCredentialsDto,
    service: DashboardService = Depends(get_dashboard_service),
    is_owner: bool = Depends(is_dashboard_owner),
) -> DashboardResponseDto:
    return service.bind_integration_credentials(pk, schema)


@router.delete("/dashboards/{pk}/users/")
def delete_dashboard_users(
    pk: int,
    dashboards: BulkDeleteDto,
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
) -> Dict[str, str]:
    service.delete_dashboard_users(pk, dashboards.ids, user)
    return {"message": "Successfully deleted!"}


@router.post("/dashboards/{pk}/make-template/")
def make_dashboard_template(
    pk: int,
    schema: MakeDashboardTemplateDto,
    background_tasks: BackgroundTasks,
    service: DashboardService = Depends(get_dashboard_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(
        is_dashboard_owner
    ),  # todo: allow only for admin role users
) -> DashboardTemplateResponseDto:
    dashboard_template = service.make_dashboard_template(pk, schema, user.id)
    background_tasks.add_task(
        copy_dashboard_to_dashboard_template, service, pk, dashboard_template, user.id
    )
    return dashboard_template


@router.patch("/dashboards/{pk}/change-position/")
def change_position(
    pk: int,
    schema: ChangePositionDto,
    service: DashboardUserService = Depends(get_dashboard_user_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_dashboard_owner_or_shared),
) -> DashboardResponseDto:
    return service.change_position(pk, schema, user.id)
