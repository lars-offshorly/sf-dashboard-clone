from typing import List, Optional

from pydantic import Field

from core.dto import BaseDto
from core.models.dashboard_user import (
    DashboardTypes,
    SharedDashboardRoles,
    SharedDashboardStatuses,
)


class DashboardUserResponseDto(BaseDto):
    type_: DashboardTypes = Field(alias="type")
    shared_by: int
    role: SharedDashboardRoles
    status: SharedDashboardStatuses
    user_id: int
    folder_id: Optional[int]
    is_default: Optional[bool]
    is_favorite: Optional[bool]
    show_suggested_widgets: Optional[bool]
    position: Optional[int]
    module_position: Optional[int]
    favorite_position: Optional[int]
    auto_update: Optional[bool]
