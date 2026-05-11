from typing import Dict, Any, Optional, List

from fastapi import Query
from pydantic import Field, validator

from core.dto import AbstractBaseDto
from core.dto.base.dto import FindBase
from core.models.widget_activity import WidgetActivityTypes


class WidgetActivityRequestDto(AbstractBaseDto):
    widget_id: int
    actor_id: int
    activity_type: WidgetActivityTypes
    details: Optional[Dict[str, Any]] = Field(default_factory=dict)


class FilterWidgetActivityDto(FindBase):
    widget_id: Optional[int] = Field(None, hidden_from_schema=True)
    actor_id__in: Optional[str] = Field(
        Query(None, description="Multiple values should be separated by commas.")
    )
    activity_type__in: Optional[str] = Field(
        Query(None, description="Multiple values should be separated by commas.")
    )

    @validator("activity_type__in", pre=False)
    def convert_to_list_enum(cls, v):
        if isinstance(v, str):
            values = [x.strip() for x in v.replace("[", "").replace("]", "").split(",")]
            return [
                getattr(WidgetActivityTypes, x)
                for x in values
                if hasattr(WidgetActivityTypes, x)
            ]
        return v

    @validator("actor_id__in", pre=False)
    def convert_to_list_int(cls, v):
        if isinstance(v, str):
            values = [x.strip() for x in v.replace("[", "").replace("]", "").split(",")]
            return [int(x) for x in values if x.isnumeric()]
        return v
