from typing import Optional

from core.common.enum import BonusTriggerTypes, BonusTriggerOperations
from core.dto import BaseDto


class BonusTriggerResponseDto(BaseDto):
    id: int
    type: BonusTriggerTypes
    duration_days: Optional[int]
    condition_days: Optional[int]
    condition_value: Optional[int]
    operation: BonusTriggerOperations
    points: int
