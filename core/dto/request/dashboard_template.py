from typing import List, Optional

from fastapi import Query
from pydantic import Field, validator

from core.common.enum import (
    DashboardModules,
    DashboardTemplateUID,
    RelationTypes,
    Integrations,
)
from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, DataMigrationMixin, FindBase


class DashboardTemplateRequestDto(BaseDto):
    name: str
    color: str
    category_id: Optional[int]
    module: Optional[DashboardModules] = DashboardModules.dashboards
    useful_for: Optional[List[str]]
    description: Optional[str]
    integration: Optional[Integrations]


class DashboardTemplateForDataMigrationDto(
    DashboardTemplateRequestDto, DataMigrationMixin
):
    uid: Optional[DashboardTemplateUID]
    scope: Optional[List[str]]
    deleted: Optional[bool] = Field(False)


class UpdateDashboardTemplateDto(BaseDto):
    name: Optional[str]
    color: Optional[str]
    module: Optional[DashboardModules]
    category_id: Optional[int]
    useful_for: Optional[List[str]]
    description: Optional[str]
    integration: Optional[Integrations]


class FilterDashboardTemplateDto(AbstractBaseDto, FindBase):
    name: Optional[str]
    category_id: Optional[int]
    module: Optional[DashboardModules]
    uid: Optional[DashboardTemplateUID]
    scope__overlaps: Optional[List[str]] = Field(
        Query(default=None, include_in_schema=False)
    )


class UseDashboardTemplateDto(AbstractBaseDto):
    id_: int = Field(alias="id")
    relation_id: Optional[int]
    relation_type: Optional[RelationTypes]


class UseDashboardTemplateModuleDto(AbstractBaseDto):
    module: Optional[DashboardModules]


class BulkUpdateDashboardTemplateDto(BaseDto):
    id: int
    name: str
