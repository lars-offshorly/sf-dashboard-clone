from typing import List, Optional

from fastapi import Query
from pydantic import Field, validator

from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, FindBase
from core.models.dashboard_user import (
    DashboardTypes,
    SharedDashboardRoles,
    SharedDashboardStatuses,
)


class DashboardUserRequestDto(BaseDto):
    user_id: int
    dashboard_id: int
    shared_by: int
    role: SharedDashboardRoles
    folder_id: Optional[int]
    is_default: Optional[bool]
    is_favorite: Optional[bool]
    status: Optional[SharedDashboardStatuses]
    type_: DashboardTypes = Field(alias="type")
    external_data: Optional[List[str]]
    auto_update: Optional[bool]


class FilterDashboardUserDto(AbstractBaseDto, FindBase):
    type_: Optional[DashboardTypes] = Field(alias="type")
    shared_by: Optional[int]
    dashboard_id: Optional[int]
    user_id: Optional[int]
    folder_id: Optional[int]
    is_default: Optional[bool]
    is_favorite: Optional[bool]
    status: Optional[SharedDashboardStatuses]


class DashboardUserDto(AbstractBaseDto):
    type_: Optional[DashboardTypes] = Field(alias="type")
    dashboard_id: Optional[int]
    user_id: Optional[int]
    folder_id: Optional[int]
    is_default: Optional[bool]
    is_favorite: Optional[bool]
    status: Optional[SharedDashboardStatuses]
    show_suggested_widgets: Optional[bool]
    position: Optional[int] = Field(gt=0)
    module_position: Optional[int] = Field(gt=0)
    auto_update: Optional[bool]


class FilterDashboardUser(DashboardUserDto, FindBase):
    user_id__in: Optional[str] = Field(
        Query(None, description="Multiple values should be separated by commas.")
    )

    @validator("user_id__in", pre=False)
    def convert_to_list(cls, v):
        if isinstance(v, str):
            return [
                int(id_.strip())
                for id_ in v.replace("[", "").replace("]", "").split(",")
            ]
        return v


class ShareDashboardUserDto(BaseDto):
    user_id: int
    role: SharedDashboardRoles


class ChangeUserRoleDto(AbstractBaseDto):
    user_id: int
    role: SharedDashboardRoles


class ChangeDashboardUserStatusDto(AbstractBaseDto):
    status: SharedDashboardStatuses

    class Config:
        schema_extra = {"example": {"status": SharedDashboardStatuses.ACCEPTED.value}}
