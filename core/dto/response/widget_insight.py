from typing import Optional

from core.dto import BaseDto


class WidgetInsightResponseDto(BaseDto):
    widget_id: int
    data: Optional[str]
