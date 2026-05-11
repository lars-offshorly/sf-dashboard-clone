from typing import Optional

from core.dto import BaseDto


class UserSettingsRequestDto(BaseDto):
    user_id: int
    current_dashboard_id: Optional[int]


class UpdateUserSettingsDto(BaseDto):
    current_dashboard_id: Optional[int]
