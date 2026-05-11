from typing import Optional

from pydantic import Field

from core.dto.base.dto import FindBase, BaseDto


class FilterWidgetInsightDto(FindBase):
    widget_id: Optional[int]


class WidgetInsightRequestDto(BaseDto):
    widget_id: Optional[int] = Field(None, hidden_from_schema=True)
    data: Optional[str]
