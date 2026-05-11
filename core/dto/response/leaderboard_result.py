import datetime

from core.dto import BaseDto


class LeaderboardResultResponseDto(BaseDto):
    user_id: int
    rank: int
    widget_id: int
    date: datetime.date
    points: int
