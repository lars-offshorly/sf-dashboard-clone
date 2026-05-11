from typing import Optional

from pydantic import Field, validator

from core.common.enum import DashboardModules
from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, DataMigrationMixin, FindBase
from core.util.camelcase.humps import decamelize


class WidgetCategoryRequestDto(BaseDto):
    name: str
    category_id: Optional[int]
    order: Optional[int]
    modules: Optional[list[DashboardModules]] = Field(
        default_factory=DashboardModules.items
    )


class UpdateWidgetCategoryDto(BaseDto):
    name: Optional[str]
    order: Optional[int]
    modules: Optional[list[DashboardModules]]


class FilterWidgetCategoryDto(AbstractBaseDto, FindBase):
    name: Optional[str]
    category_id: Optional[int]
    modules__in: Optional[str] = Field(alias="module")

    @validator("modules__in", pre=False)
    def convert_to_list(cls, v):
        if isinstance(v, str):
            return [decamelize(v)]
        return v


class WidgetCategoryForDataMigrationDto(WidgetCategoryRequestDto, DataMigrationMixin):
    pass
