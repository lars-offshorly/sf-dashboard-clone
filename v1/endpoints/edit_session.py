from fastapi import APIRouter, Depends

from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.response.edit_session import EditSessionResponseDto
from core.dto.request.edit_session import EditSessionUpdateDto, FilterEditSessionDto
from core.security.auth import is_authenticated
from core.security.permissions import (
    is_dashboard_owner_or_shared,
    is_dashboard_edit_session_owner_or_shared,
)
from core.services.edit_session import EditSessionService, get_edit_session_service

router = APIRouter(tags=["edit_session"])


@router.get("/edit-sessions/{pk}/")
def get_edit_session(
    pk: int,
    is_dashboard_user: bool = Depends(is_dashboard_owner_or_shared),
    user: User = Depends(is_authenticated),
    service: EditSessionService = Depends(get_edit_session_service),
) -> EditSessionResponseDto:
    return service.get_or_create(pk, user.id)


@router.get("/edit-sessions/")
def get_edit_sessions(
    filter_query: FilterEditSessionDto = Depends(),
    service: EditSessionService = Depends(get_edit_session_service),
    is_dashboards_edit_session_user: bool = Depends(
        is_dashboard_edit_session_owner_or_shared
    ),
) -> PaginatedResponse[EditSessionResponseDto]:  # type: ignore
    return service.get_list(filter_query)


@router.put("/edit-sessions/{pk}/")
def update_edit_session(
    pk: int,
    schema: EditSessionUpdateDto,
    user: User = Depends(is_authenticated),
    is_dashboard_user: bool = Depends(is_dashboard_owner_or_shared),
    service: EditSessionService = Depends(get_edit_session_service),
) -> EditSessionResponseDto:
    schema.updated_by = user.id
    return service.put_update(pk, schema)
