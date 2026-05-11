from typing import Optional

from pydantic import validator

from core.common.enum import Modules, validate_str_enum
from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, FindBase


class DataSourceRequestDto(BaseDto):
    name: str
    module: str
    color: Optional[str]

    @validator("module")
    def validate_choice(cls, value):
        return validate_str_enum(value, Modules)


class UpdateDataSourceDto(BaseDto):
    name: Optional[str]
    module: Optional[str]
    color: Optional[str]

    @validator("module")
    def validate_choice(cls, value):
        if value is not None:
            return validate_str_enum(value, Modules)
        return value


class FilterDataSourceDto(AbstractBaseDto, FindBase):
    name: Optional[str]
    module: Optional[str]

    @validator("module")
    def validate_choice(cls, value):
        if value is not None:
            return validate_str_enum(value, Modules)
        return value
