from fastapi import APIRouter, Depends

from core.dto.common.user import User
from core.dto.request.auto_accept import AutoAcceptDto, UpdateAutoAcceptDto
from core.dto.response.auto_accept import AutoAcceptResponseDto
from core.security.auth import is_authenticated
from core.services.auto_accept import AutoAcceptService, get_auto_accept_service

router = APIRouter(tags=["auto_accept"])


@router.get("/auto-accept/")
def get_auto_accept_settings(
    service: AutoAcceptService = Depends(get_auto_accept_service),
    user: User = Depends(is_authenticated),
) -> AutoAcceptResponseDto:
    return service.get_by_user_id(user_id=user.id)


@router.post("/auto-accept/")
def create_auto_accept_settings(
    auto_accept: AutoAcceptDto,
    service: AutoAcceptService = Depends(get_auto_accept_service),
    user: User = Depends(is_authenticated),
) -> AutoAcceptResponseDto:
    auto_accept.created_by = user.id
    auto_accept.user_id = user.id
    return service.add(auto_accept)


@router.patch("/auto-accept/")
def auto_accept_settings(
    auto_accept: UpdateAutoAcceptDto,
    service: AutoAcceptService = Depends(get_auto_accept_service),
    user: User = Depends(is_authenticated),
) -> AutoAcceptResponseDto:
    return service.update(user.id, auto_accept)
