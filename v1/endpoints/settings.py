from typing import Dict

from fastapi import APIRouter, Depends

from core.dto.common.user import User
from core.dto.request.settings import UpdateSettingsDto, SettingsRequestDto
from core.dto.response.settings import (
    SettingsResponseDto,
)
from core.security.auth import is_authenticated
from core.security.permissions import (
    is_admin,
)
from core.services.settings import SettingsService, get_settings_service

router = APIRouter(tags=["settings"])


@router.get("/settings/")
def get_settings(
    service: SettingsService = Depends(get_settings_service),
    user: User = Depends(is_authenticated),
) -> list[SettingsResponseDto]:
    return service.filter_by_dict({}).all()


@router.post("/settings/")
def create_settings(
    settings: SettingsRequestDto,
    service: SettingsService = Depends(get_settings_service),
    user: User = Depends(is_authenticated),
    is_admin: bool = Depends(is_admin),
) -> SettingsResponseDto:
    settings.created_by = user.id
    settings.updated_by = user.id
    return service.add(settings)


@router.patch("/settings/{pk}/")
def update_settings(
    pk: int,
    settings: UpdateSettingsDto,
    service: SettingsService = Depends(get_settings_service),
    user: User = Depends(is_authenticated),
    is_admin: bool = Depends(is_admin),
) -> SettingsResponseDto:
    settings.updated_by = user.id
    return service.patch(pk, settings)


@router.delete("/settings/{pk}/")
def delete_settings(
    pk: int,
    service: SettingsService = Depends(get_settings_service),
    user: User = Depends(is_authenticated),
    is_admin: bool = Depends(is_admin),
) -> Dict[str, str]:
    service.remove_by_id(pk)
    return {"message": "Successfully deleted!"}
