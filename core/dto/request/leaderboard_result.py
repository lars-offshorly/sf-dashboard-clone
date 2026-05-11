import datetime
from typing import Optional

from pydantic import Field

from core.dto import BaseDto
from core.dto.base.dto import FindBase


class FilterLeaderboardResultDto(FindBase):
    date: Optional[datetime.date]
    rank: Optional[int]
    user_id: Optional[int]
    widget_id: Optional[int] = Field(None, hidden_from_schema=True)
    latest_date: Optional[bool]
    participants_limit: Optional[int]
    points__gte: Optional[int]
    points__lte: Optional[int]


class LeaderboardResultRequestDto(BaseDto):
    user_id: int
    rank: int
    widget_id: int
    date: datetime.date
    points: int
