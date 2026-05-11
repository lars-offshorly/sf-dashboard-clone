from typing import Optional

from core.common.enum import BonusTriggerOperations, BonusTriggerTypes
from core.dto.base.dto import FindBase, BaseDto


class BonusTriggerRequestDto(BaseDto):
    widget_id: int
    type: BonusTriggerTypes
    duration_days: int
    condition_days: int
    condition_value: int
    operation: BonusTriggerOperations
    points: int


class UpdateBonusTriggerDto(BaseDto):
    type: Optional[BonusTriggerTypes]
    duration_days: Optional[int]
    condition_days: Optional[int]
    condition_value: Optional[int]
    operation: Optional[BonusTriggerOperations]
    points: Optional[int]


class FilterBonusTriggerDto(FindBase):
    widget_id: int
