from typing import Dict

from fastapi import APIRouter, Depends

from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.bonus_trigger import (
    FilterBonusTriggerDto,
    BonusTriggerRequestDto,
    UpdateBonusTriggerDto,
)
from core.dto.response.bonus_trigger import BonusTriggerResponseDto
from core.security.auth import is_authenticated
from core.security.permissions import (
    is_widget_bonus_trigger_owner,
    is_bonus_trigger_owner,
    is_bonus_triggers_owner,
)
from core.services.bonus_trigger import BonusTriggerService, get_bonus_trigger_service

router = APIRouter(tags=["bonus-trigger"])


@router.get("/bonus-triggers/")
def get_bonus_triggers(
    filter_query: FilterBonusTriggerDto = Depends(),
    service: BonusTriggerService = Depends(get_bonus_trigger_service),
    is_owner: bool = Depends(is_bonus_triggers_owner),
) -> PaginatedResponse[BonusTriggerResponseDto]:  # type: ignore
    return service.get_list(filter_query)


@router.post("/bonus-triggers/")
def create_bonus_trigger(
    bonus_trigger: BonusTriggerRequestDto,
    service: BonusTriggerService = Depends(get_bonus_trigger_service),
    user: User = Depends(is_authenticated),
    is_widget_owner=Depends(is_widget_bonus_trigger_owner),
) -> BonusTriggerResponseDto:
    bonus_trigger.created_by = user.id
    return service.create_bonus_trigger(bonus_trigger)


@router.get("/bonus-triggers/{pk}/")
def get_bonus_trigger(
    pk: int,
    service: BonusTriggerService = Depends(get_bonus_trigger_service),
    is_owner: bool = Depends(is_bonus_trigger_owner),
) -> BonusTriggerResponseDto:
    return service.get_by_id(pk)


@router.patch("/bonus-triggers/{pk}/")
def update_bonus_trigger(
    pk: int,
    bonus_trigger: UpdateBonusTriggerDto,
    service: BonusTriggerService = Depends(get_bonus_trigger_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_bonus_trigger_owner),
) -> BonusTriggerResponseDto:
    bonus_trigger.updated_by = user.id
    return service.update_bonus_trigger(pk, bonus_trigger)


@router.delete("/bonus-triggers/{pk}/")
def delete_bonus_trigger(
    pk: int,
    service: BonusTriggerService = Depends(get_bonus_trigger_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_bonus_trigger_owner),
) -> Dict[str, str]:
    service.delete_bonus_trigger(pk, user.id)
    return {"message": "Successfully deleted!"}
