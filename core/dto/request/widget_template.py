from typing import Optional

from fastapi import Query
from pydantic import Field, root_validator

from core.common.enum import WidgetTemplateUID
from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, DataMigrationMixin, FindBase
from core.dto.request.widget_settings import (
    SettingsForWidgetTemplateDto,
    UseWidgetTemplateSettingsDto,
)
from core.exceptions import ValidationError


class WidgetTemplateRequestDto(BaseDto):
    name: str
    type_id: int
    dashboard_template_id: Optional[int]
    description: Optional[str]
    widget_category_id: Optional[int]
    icon: Optional[str]
    details: Optional[str]
    settings: Optional[SettingsForWidgetTemplateDto]


class WidgetTemplateForDataMigrationDto(WidgetTemplateRequestDto, DataMigrationMixin):
    uid: Optional[WidgetTemplateUID]
    scope: Optional[list[str]]
    repopulate_fields: Optional[bool]
    is_system_generated: Optional[bool] = Field(True)
    deleted: Optional[bool] = Field(False)


class SharedWidgetTemplateDto(WidgetTemplateRequestDto):
    dashboard_template_id: Optional[int] = None
    shared_by: Optional[int]
    parent_id: Optional[int]


class UpdateWidgetTemplateDto(BaseDto):
    name: Optional[str]
    icon: Optional[str]
    description: Optional[str]
    widget_category_id: Optional[int]
    details: Optional[str]


class FilterWidgetTemplateDto(BaseDto, FindBase):
    name: Optional[str]
    type_id: Optional[int]
    dashboard_template_id: Optional[int]
    widget_category_id: Optional[int]
    shared_by: Optional[int]
    parent_id: Optional[int]
    uid: Optional[WidgetTemplateUID]
    scope__overlaps: Optional[list[str]] = Field(
        Query(default=None, include_in_schema=False)
    )

    @root_validator()
    def filter_attr_check(cls, values):
        dashboard_template_id = values.get("dashboard_template_id")
        widget_category_id = values.get("widget_category_id")
        uid = values.get("uid")

        if not dashboard_template_id and not widget_category_id and not uid:
            raise ValidationError(
                "Either 'dashboard_template_id' or 'widget_category_id' or 'uid' must be provided."
            )
        return values


class UseWidgetTemplateDto(BaseDto):
    dashboard_id: int
    settings: UseWidgetTemplateSettingsDto
    order: Optional[int]


class ShareWidgetTemplateDto(AbstractBaseDto):
    shared_to: list[int]


class FilterSuggestedWidgetTemplateDto(AbstractBaseDto, FindBase):
    dashboard_id: int
    scope__overlaps: Optional[list[str]] = Field(
        Query(default=None, include_in_schema=False)
    )


class BulkUpdateWidgetTemplateDto(BaseDto):
    id: int
    name: str
