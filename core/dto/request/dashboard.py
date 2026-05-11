from typing import List, Optional

from fastapi import Query
from pydantic import Field, root_validator

from core.common.enum import (
    DashboardModules,
    PlacementDirections,
    RelationTypes,
    Integrations,
)
from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, FindBase
from core.dto.request.dashboard_user import ShareDashboardUserDto
from core.exceptions import ValidationError
from core.models.dashboard_user import DashboardTypes
from core.util.camelcase.humps import decamelize


class DashboardRequestDto(BaseDto):
    name: str = Field(max_length=200, regex=r"^[a-zA-Z0-9 \-]+$")
    color: str
    module: Optional[DashboardModules] = DashboardModules.dashboards
    relation_id: Optional[str]
    relation_type: Optional[RelationTypes]
    folder_id: Optional[int]
    is_default: Optional[bool]
    is_favorite: Optional[bool]
    auto_update: Optional[bool]

    @root_validator()
    def validate_ordering_module(cls, values):
        # validate folder by module
        if (
            values.get("module") != DashboardModules.dashboards
            and values.get("folder_id") is not None
        ):
            raise ValidationError(
                detail=f"{values.get('module').value} module has no Folder."
            )

        # validate default and favorite
        if values.get("is_default") is True:
            values["is_favorite"] = True
        return values


class CreateDashboardDto(BaseDto):
    name: str = Field(max_length=200, regex=r"^[a-zA-Z0-9 \-]+$")
    color: str
    dashboard_template_id: Optional[int]
    module: Optional[DashboardModules] = DashboardModules.dashboards
    relation_id: Optional[str]
    relation_type: Optional[RelationTypes]
    integration: Optional[Integrations]


class UpdateDashboardDto(BaseDto):
    name: Optional[str] = Field(max_length=200, regex=r"^[a-zA-Z0-9 \-]+$")
    color: Optional[str]
    # folder_id: Optional[int]
    is_default: Optional[bool]
    is_favorite: Optional[bool]
    relation_type: Optional[RelationTypes] = Field(hidden_from_schema=True)
    integration: Optional[Integrations]
    auto_update: Optional[bool]
    # position: Optional[int] = Field(gt=0)
    # module_position: Optional[int] = Field(gt=0)


class FilterDashboardDto(AbstractBaseDto, FindBase):
    ordering: Optional[str]
    name: Optional[str]
    module: Optional[DashboardModules]
    relation_id: Optional[str]
    relation_type: Optional[RelationTypes]
    type_: Optional[List[DashboardTypes]] = Field(Query(alias="type", default=None))
    user_id: Optional[int]
    folder_id: Optional[int]
    is_default: Optional[bool]
    is_favorite: Optional[bool]
    exclude_id__in: Optional[str]

    @root_validator()
    def validate_ordering_module(cls, values):
        ordering = decamelize(values.get("ordering"))
        if ordering and ordering not in {"name", "-name", "created_at", "-created_at"}:
            raise ValidationError(detail="Wrong ordering attribute given.")
        if values.get("is_favorite"):
            ordering = "favorite_position"
        elif values.get("module") in [DashboardModules.dashboards, None]:
            ordering = ordering if ordering else "position"
        else:
            ordering = ordering if ordering else "module_position"
        values["ordering"] = ordering
        return values


class ShareDashboardDto(BaseDto):
    shared_to: List[ShareDashboardUserDto]


class FilterForDeleteDto(AbstractBaseDto):
    dashboard_id__in: List[int]
    user_id: int


class MakeDashboardTemplateDto(AbstractBaseDto):
    category_id: int


class CreateFromTemplateDto(CreateDashboardDto):
    relation_id: Optional[str]
    relation_type: Optional[RelationTypes]


class ChangePositionDto(AbstractBaseDto):
    placement_direction: Optional[PlacementDirections] = Field(
        PlacementDirections.ABOVE
    )
    target_folder_id: Optional[int] = Field(None, ge=1)
    target_dashboard_id: Optional[int] = Field(None, ge=-1)
    module: DashboardModules


class BindIntegrationCredentialsDto(AbstractBaseDto):
    integration_credentials_id: int
