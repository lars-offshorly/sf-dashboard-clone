from typing import Optional

from fastapi.params import Query
from pydantic import Field, validator

from core.dto import BaseDto, AbstractBaseDto
from core.dto.base.dto import FindBase


class EditSessionUpdateDto(AbstractBaseDto):
    updated_by: Optional[int] = Field(None, hidden_from_schema=True)
    editor_id: Optional[int]


class EditSessionCreateDto(BaseDto):
    id: int
    dashboard_id: int
    created_by: int


class FilterEditSessionDto(FindBase):
    dashboard_id__in: str = Field(
        Query(..., description="Multiple values should be separated by commas.")
    )

    @validator("dashboard_id__in")
    def to_list_int(cls, v):
        return [int(c) for c in v.split(",") if c.isnumeric()]
