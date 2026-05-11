from typing import Optional, List

from fastapi import Query
from pydantic import Field, validator

from core.common.enum import DashboardModules, WidgetTemplateUID, WidgetTypeIds
from core.dto import BaseDto
from core.dto.common.widget import CustomDataSourceDto
from core.dto.base.dto import AbstractBaseDto, FindBase
from core.dto.request.dataset import DatasetForBulkCreateDto
from core.dto.request.formula import FormulaForBulkCreateDto
from core.dto.request.parameter import ParameterForBulkCreateDto
from core.dto.request.widget_settings import WidgetSettingsRequestDto
from core.exceptions import ValidationError


class WidgetRequestDto(BaseDto):
    name: str
    order: int
    type_id: int
    dashboard_id: int
    description: Optional[str]
    settings: Optional[WidgetSettingsRequestDto]
    is_leaderboard_root: Optional[bool]
    parent_id: Optional[int]
    widget_template_uid: Optional[WidgetTemplateUID] = Field(
        default=None, hidden_from_schema=True
    )
    custom_data_sources: Optional[List[CustomDataSourceDto]]
    repopulate_fields: Optional[bool]


class UpdateWidgetDto(BaseDto):
    name: Optional[str]
    order: Optional[int]
    description: Optional[str]
    repopulate_fields: Optional[bool]
    is_leaderboard_root: Optional[bool]
    custom_data_sources: Optional[List[CustomDataSourceDto]]

    @staticmethod
    def validate_repopulate_fields(value):
        if value:
            raise ValidationError(detail="repopulateFields must be false or null")
        return value


class WidgetForBulkCreateDto(WidgetRequestDto):
    id: int
    dashboard_id: Optional[int]  # type: ignore
    repopulate_fields: Optional[bool]
    datasets: Optional[List[DatasetForBulkCreateDto]]
    parameters: Optional[List[ParameterForBulkCreateDto]]
    formula: Optional[List[FormulaForBulkCreateDto]]

    @validator("type_id", pre=False)
    def validate_widget_type(cls, value, values, config, field):
        if value not in {
            WidgetTypeIds.TEXT,
            WidgetTypeIds.NUMERIC,
            WidgetTypeIds.EMBED,
            WidgetTypeIds.LIST,
            WidgetTypeIds.CHART,
        }:
            raise ValidationError(
                detail=f"Widget type '{value}' can't be used in bulk create"
            )
        return value


class WidgetsBulkCreateDto(AbstractBaseDto):
    dashboard_id: int
    widgets: List[WidgetForBulkCreateDto]

    @validator("widgets", pre=False)
    def validate_unique_ids(
        cls, value: List[WidgetForBulkCreateDto], values, config, field
    ):
        ids = []
        for widget in value:
            ids.append(widget.id)
            for dataset in widget.datasets or []:
                ids.append(dataset.id)

            for parameter in widget.parameters or []:
                ids.append(parameter.id)

            for formula in widget.formula or []:
                ids.append(formula.id)

        if len(ids) != len(set(ids)):
            raise ValidationError(
                detail="Ids of widgets, datasets, formulas and parameters must be unique"
            )

        return value


class FilterWidgetDto(AbstractBaseDto, FindBase):
    id__in: Optional[List[int]] = Field(Query(None))
    per_page: Optional[int] = Field(10, le=26, ge=1)
    name: Optional[str]
    type_id: Optional[int]
    dashboard_id: int
    x_axis_lte: Optional[int]
    x_axis_gte: Optional[int]
    y_axis_lte: Optional[int]
    y_axis_gte: Optional[int]
    repopulate_fields: Optional[bool]


class FilterLeaderboardWidgetsDto(FilterWidgetDto):
    type_id: Optional[int | WidgetTypeIds] = Field(hidden_from_schema=True)
    dashboard_id: Optional[int]  # type:ignore


class UseTemplatedWidgetDto(WidgetRequestDto):
    dashboard_id: Optional[int]  # type: ignore
    order: Optional[int]  # type: ignore
    repopulate_fields: Optional[bool]
    is_system_generated: Optional[bool] = Field(False)
    widget_template_uid: Optional[WidgetTemplateUID] = Field(None, alias="uid")


class SaveToLibrariesDto(AbstractBaseDto):
    icon: Optional[str]
    name: Optional[str]
    details: Optional[str]


class ConvertToWidgetTemplateDto(SaveToLibrariesDto):
    widget_category_id: int
    dashboard_template_id: Optional[int]


class RecentlyUsedWidgetsDto(AbstractBaseDto, FindBase):
    module: Optional[DashboardModules] = Field(DashboardModules.dashboards)
    name: Optional[str]
