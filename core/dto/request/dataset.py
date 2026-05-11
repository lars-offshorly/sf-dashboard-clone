from datetime import date
from typing import Any, Dict, List, Optional

from pydantic import Field

from core.common.enum import Modules
from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, DataMigrationMixin, FindBase
from core.dto.request.weaves import WeavesSourceDto


class BaseFilterDatasetDto(AbstractBaseDto, FindBase):
    name: Optional[str]
    data_source: Optional[str]
    module: Optional[Modules]


class BaseDatasetDto(BaseDto):
    name: str
    color: str
    color_type: str
    abbreviation: Optional[str]
    data_source: str
    sub_collection: Optional[str]
    filters: Optional[Dict[str, Any]]
    module: Modules
    description: Optional[str]
    operation: Optional[str]
    start_date: Optional[date]
    end_date: Optional[date]
    collection: Optional[str]
    order: Optional[int]
    condition_points: Optional[int]
    range: Optional[List[int]]
    graphql_query: Optional[str]
    as_of_date: Optional[date]
    weaves_source: Optional[WeavesSourceDto]


class DatasetForBulkCreateDto(BaseDatasetDto):
    id: int = Field(
        None, description="Used to map related instances during bulk create."
    )


class DatasetRequestDto(BaseDatasetDto):
    widget_id: int


class UpdateDatasetDto(BaseDto):
    name: Optional[str]
    abbreviation: Optional[str]
    data_source: Optional[str]
    sub_collection: Optional[str]
    module: Optional[Modules]
    color: Optional[str]
    color_type: Optional[str]
    filters: Optional[Dict[str, Any]]
    description: Optional[str]
    operation: Optional[str]
    start_date: Optional[date]
    end_date: Optional[date]
    collection: Optional[str]
    order: Optional[int]
    condition_points: Optional[int]
    range: Optional[List[int]]
    graphql_query: Optional[str]
    as_of_date: Optional[date]
    weaves_source: Optional[WeavesSourceDto]


class FilterDatasetDto(BaseFilterDatasetDto):
    widget_id: int


class DatasetIdsDto(AbstractBaseDto):
    id__in: List[int]
    widget_id: int
    user_id: int


class DatesetForWidgetTemplateDto(BaseDatasetDto):
    widget_id: Optional[int]  # type: ignore
    widget_template_id: Optional[int]


class DatesetForWidgetTemplateRequestDto(BaseDatasetDto):
    widget_template_id: int


class FilterDatasetForWidgetTemplate(BaseFilterDatasetDto):
    widget_template_id: int


class DatasetForDataMigrationDto(DatesetForWidgetTemplateDto, DataMigrationMixin):
    pass
