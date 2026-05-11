from datetime import date
from typing import List, Optional

from pydantic import Field

from core.common.enum import ParameterSortTypes
from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, DataMigrationMixin, FindBase


class ParameterBaseDto(BaseDto):
    name: str
    fields: List[str]
    field_titles: Optional[List[str]]
    parameter_type: Optional[str]
    display_name: Optional[str]
    filter_type: Optional[str]
    filter_id: Optional[str]
    number_min: Optional[float]
    number_max: Optional[float]
    number_interval: Optional[float]
    date_from: Optional[date]
    date_to: Optional[date]
    date_interval: Optional[str]
    order: Optional[int]
    sort_type: Optional[ParameterSortTypes]


class BaseFilterParameterDto(AbstractBaseDto, FindBase):
    name: Optional[str]
    parameter_type: Optional[str]
    display_name: Optional[str]
    filter_type: Optional[str]


class ParameterForBulkCreateDto(ParameterBaseDto):
    id: int = Field(
        None, description="Used to map related instances during bulk create."
    )


class ParameterRequestDto(ParameterBaseDto):
    widget_id: int


class ParameterForWidgetTemplateRequestDto(ParameterBaseDto):
    widget_template_id: int


class FilterParameterDto(BaseFilterParameterDto):
    widget_id: int


class FilterParameterForWidgetTemplateDto(BaseFilterParameterDto):
    widget_template_id: int


class UpdateParameterDto(BaseDto):
    name: Optional[str]
    fields: Optional[List[str]]
    field_titles: Optional[List[str]]
    parameter_type: Optional[str]
    display_name: Optional[str]
    filter_type: Optional[str]
    filter_id: Optional[str]
    number_min: Optional[float]
    number_max: Optional[float]
    number_interval: Optional[float]
    date_from: Optional[date]
    date_to: Optional[date]
    date_interval: Optional[str]
    order: Optional[int]
    sort_type: Optional[ParameterSortTypes]


class ParameterIdsDto(AbstractBaseDto):
    id__in: List[int]
    widget_id: int
    user_id: int


class ParameterForWidgetTemplateDto(ParameterRequestDto):
    widget_id: Optional[int]  # type: ignore
    widget_template_id: Optional[int]


class ParameterForDataMigrationDto(
    ParameterForWidgetTemplateRequestDto, DataMigrationMixin
):
    pass
