from typing import Optional, List, Dict, Any

from fastapi import Query
from pydantic import Field, validator

from core.dto import AbstractBaseDto
from core.dto.base.dto import FindBase
from core.exceptions import ValidationError
from core.models.dashboard_activity import DashboardActivityTypes


class FilterDashboardActivity(FindBase):
    dashboard_id: Optional[int] = Field(None, hidden_from_schema=True)
    activity_type__in: Optional[str] = Field(
        Query(None, description="Multiple values should be separated by commas.")
    )
    actor_id__in: Optional[str] = Field(
        Query(None, description="Multiple values should be separated by commas.")
    )
    widget_name: Optional[str]

    @validator("activity_type__in", pre=False)
    def convert_to_list_enum(cls, v):
        if isinstance(v, str):
            values = [x.strip() for x in v.replace("[", "").replace("]", "").split(",")]
            return [
                getattr(DashboardActivityTypes, x)
                for x in values
                if hasattr(DashboardActivityTypes, x)
            ]
        return v

    @validator("actor_id__in", pre=False)
    def convert_to_list_int(cls, v):
        if isinstance(v, str):
            values = [x.strip() for x in v.replace("[", "").replace("]", "").split(",")]
            return [int(x) for x in values if x.isnumeric()]
        return v


class DashboardActivityRequestDto(AbstractBaseDto):
    dashboard_id: int
    actor_id: int
    activity_type: DashboardActivityTypes
    details: Optional[Dict[str, Any]]
