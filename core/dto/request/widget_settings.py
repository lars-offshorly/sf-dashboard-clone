import datetime
from typing import List, Optional

from pydantic import Field

from core.common.enum import LeaderboardRankingRules
from core.dto import AbstractBaseDto, BaseDto
from core.dto.base.dto import DataMigrationMixin


class ChartSeriesDto(AbstractBaseDto):
    name: Optional[str]
    color_type: Optional[str]
    color: Optional[str]
    dash_type: Optional[str]
    line_color_type: Optional[str]
    line_color: Optional[str]
    thickness: Optional[int]
    opacity: Optional[int]
    show_label: Optional[bool]
    sort: Optional[str]


class ChartYAxisPositionDto(AbstractBaseDto):
    value_id: Optional[int]
    name: Optional[str]
    position: Optional[str]


class ColumnFormatDto(AbstractBaseDto):
    column_id: Optional[str]
    format_type: Optional[str]
    decimal: Optional[int]
    symbol: Optional[str]
    symbol_alignment: Optional[str]
    date_format: Optional[str]
    invalid: Optional[bool]


class TimePeriodFilter(AbstractBaseDto):
    id: Optional[str]
    filter_name: Optional[str]
    type: Optional[str]
    value: Optional[str]


class BaseWidgetSettingsDto(BaseDto):
    height: Optional[int]
    width: Optional[int]
    font_family: Optional[str]
    font_style: Optional[str]
    format: Optional[str]
    alignment: Optional[str]
    show_time_period: Optional[bool]
    show_comparison_rate: Optional[bool]
    x_axis: Optional[int] = Field(ge=0)
    y_axis: Optional[int] = Field(ge=0)
    decimal: Optional[int]
    currency: Optional[str]
    chart_type: Optional[str]
    chart_legend_position: Optional[str]
    chart_legend_symbol: Optional[str]
    chart_show_details: Optional[List[str]]
    chart_x_axis_position: Optional[str]
    chart_x_axis_min_value_type: Optional[str]
    chart_x_axis_min_value: Optional[int]
    chart_x_axis_max_value_type: Optional[str]
    chart_x_axis_max_value: Optional[int]
    chart_y_axis_min_value_type: Optional[str]
    chart_y_axis_min_value: Optional[int]
    chart_y_axis_max_value_type: Optional[str]
    chart_y_axis_max_value: Optional[int]
    chart_x_axis_interval: Optional[int]
    chart_y_axis_interval: Optional[int]
    list_column_number: Optional[int]
    list_column_width: Optional[int]
    list_column_auto: Optional[bool]
    list_hide_column: Optional[List[str]]
    list_column_font: Optional[str]
    list_column_size: Optional[int]
    list_column_font_size: Optional[str]
    list_column_style: Optional[str]
    list_column_color_type: Optional[str]
    list_column_color: Optional[str]
    list_body_color_type: Optional[str]
    list_body_color: Optional[str]
    list_body_font: Optional[str]
    list_body_size: Optional[str]
    list_body_style: Optional[str]
    list_full_table: Optional[bool] = Field(default=True)
    chart_series: Optional[List[ChartSeriesDto]]
    chart_y_axis_position: Optional[List[ChartYAxisPositionDto]]
    column_formats: Optional[List[ColumnFormatDto]]
    font_size: Optional[str]
    show_events: Optional[bool]
    show_details: Optional[bool]
    participants: Optional[List[int]]
    leaderboard_ranking_rule: Optional[LeaderboardRankingRules]
    start_date: Optional[datetime.date]
    end_date: Optional[datetime.date]
    is_leaderboard_bonus_triggers_enabled: Optional[bool]
    time_period_filters: Optional[List[TimePeriodFilter]]


class WidgetSettingsRequestDto(BaseWidgetSettingsDto):
    height: Optional[int] = Field(1)
    width: Optional[int] = Field(1)
    widget_id: Optional[int]


class UpdateWidgetSettingsDto(BaseWidgetSettingsDto):
    pass


class DuplicatedWidgetCoordinatesDto(BaseDto):
    x_axis: int = Field(ge=0)
    y_axis: int = Field(ge=0)


class DuplicatedLeaderboardWidgetDto(BaseDto):
    widget_id: int


class SettingsForWidgetTemplateDto(BaseWidgetSettingsDto):
    height: Optional[int] = Field(1)
    width: Optional[int] = Field(1)
    widget_template_id: Optional[int]


class UseWidgetTemplateSettingsDto(AbstractBaseDto):
    height: Optional[int] = Field(1)
    width: Optional[int] = Field(1)
    x_axis: Optional[int] = Field(ge=0)
    y_axis: Optional[int] = Field(ge=0)


class SettingsForDataMigrationDto(SettingsForWidgetTemplateDto, DataMigrationMixin):
    pass
