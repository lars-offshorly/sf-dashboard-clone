from fastapi import APIRouter, Depends

from core.dto.common.user import User
from core.dto.request.user_settings import UpdateUserSettingsDto
from core.dto.response.user_settings import UserSettingsResponseDto
from core.security.auth import is_authenticated
from core.services.user_settings import UserSettingsService, get_user_settings_service

router = APIRouter(tags=["user"])


@router.post("/user-settings/")
def create_user_settings(
    service: UserSettingsService = Depends(get_user_settings_service),
    user: User = Depends(is_authenticated),
) -> UserSettingsResponseDto:
    return service.create(user.id)


@router.get("/user-settings/")
def get_user_settings(
    service: UserSettingsService = Depends(get_user_settings_service),
    user: User = Depends(is_authenticated),
) -> UserSettingsResponseDto:
    return service.get_or_create(user.id)


@router.patch("/user-settings/")
def update_user_settings(
    user_settings: UpdateUserSettingsDto,
    service: UserSettingsService = Depends(get_user_settings_service),
    user: User = Depends(is_authenticated),
) -> UserSettingsResponseDto:
    user_settings.updated_by = user.id
    return service.patch(user.id, user_settings)
