import datetime
from typing import Optional


from core.dto import BaseDto


class EditSessionResponseDto(BaseDto):
    id: int
    updated_by: Optional[int]
    updated_at: Optional[datetime.datetime]
    editor_id: Optional[int]
    dashboard_id: int
    is_locked: bool
