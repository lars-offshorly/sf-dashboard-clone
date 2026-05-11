from typing import Optional

from core.dto import BaseDto
from core.dto.response.bonus_trigger import BonusTriggerResponseDto


class BonusPointsResponseDto(BaseDto):
    id: int
    widget_id: int
    trigger: Optional[BonusTriggerResponseDto]
    user_id: int
    points: int
