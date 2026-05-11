from typing import Optional

from pydantic import Field, validator

from core.common.enum import DashboardModules
from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, DataMigrationMixin, FindBase
from core.util.camelcase.humps import decamelize


class WidgetTypeRequestDto(BaseDto):
    name: str
    icon: str
    modules: Optional[list[DashboardModules]] = Field(
        default_factory=DashboardModules.items
    )


class UpdateWidgetTypeDto(BaseDto):
    name: Optional[str]
    icon: Optional[str]
    modules: Optional[list[DashboardModules]]


class FilterWidgetTypeDto(AbstractBaseDto, FindBase):
    name: Optional[str]
    modules__in: Optional[str] = Field(alias="module")

    @validator("modules__in", pre=False)
    def convert_to_list(cls, v):
        if isinstance(v, str):
            return [decamelize(v)]
        return v


class WidgetTypeForDataMigrationDto(WidgetTypeRequestDto, DataMigrationMixin):
    pass
