import datetime
from typing import Optional, Dict, Any

from core.dto import AbstractBaseDto
from core.models.dashboard_activity import DashboardActivityTypes


class DashboardActivityResponseDto(AbstractBaseDto):
    id: int
    dashboard_id: int
    actor_id: int
    details: Optional[Dict[str, Any]]
    activity_type: DashboardActivityTypes
    created_at: datetime.datetime
