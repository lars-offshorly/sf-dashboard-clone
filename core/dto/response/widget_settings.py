from typing import Optional

from pydantic import Field

from core.dto import AbstractBaseDto
from core.dto.request.widget_settings import BaseWidgetSettingsDto


class WidgetSettingsResponseDto(BaseWidgetSettingsDto):
    height: int
    width: int

    class Config:
        orm_mode = True
        arbitrary_types_allowed = True


class WidgetSettingsLayoutResponseDto(AbstractBaseDto):
    height: int
    width: int
    x_axis: Optional[int] = Field(ge=0)
    y_axis: Optional[int] = Field(ge=0)
