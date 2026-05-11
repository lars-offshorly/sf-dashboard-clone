import datetime
from typing import Any, Dict, Optional

from core.dto import AbstractBaseDto
from core.models.widget_activity import WidgetActivityTypes


class WidgetActivityResponseDto(AbstractBaseDto):
    widget_id: int
    actor_id: int
    details: Optional[Dict[str, Any]]
    activity_type: WidgetActivityTypes
    created_at: datetime.datetime
