from typing import Optional

from pydantic import Field

from core.common.enum import FilterFieldTypes
from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, FindBase


class FilterFieldRequestDto(BaseDto):
    name: str
    type_: FilterFieldTypes = Field(alias="type")
    data_source_id: int
    all_true: Optional[bool]
    backend_source: Optional[str]


class UpdateFilterFieldDto(BaseDto):
    name: Optional[str]
    type_: Optional[FilterFieldTypes] = Field(alias="type")
    data_source_id: Optional[int]
    all_true: Optional[bool]
    backend_source: Optional[str]


class FilterFieldDto(AbstractBaseDto, FindBase):
    name: Optional[str]
    type_: Optional[FilterFieldTypes] = Field(alias="type")
    data_source_id: Optional[int]
