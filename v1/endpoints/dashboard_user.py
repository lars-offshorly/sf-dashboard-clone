from fastapi import APIRouter, Depends

from core.dto.common.pagination import PaginatedResponse
from core.dto.request.dashboard_user import FilterDashboardUserDto
from core.dto.response.dashboard import DashboardUserResponseDto
from core.services.dashboard_user import (
    DashboardUserService,
    get_dashboard_user_service,
)

router = APIRouter(tags=["dashboard_users"])


@router.get("/dashboard_users/")
def get_dashboard_users(
    filter_query: FilterDashboardUserDto = Depends(),
    service: DashboardUserService = Depends(get_dashboard_user_service),
) -> PaginatedResponse[DashboardUserResponseDto]:  # type: ignore
    return service.get_list(filter_query, eager=True)
