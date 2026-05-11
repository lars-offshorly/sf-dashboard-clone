from datetime import date
from typing import List, Optional, Any, Callable

from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto


class SalesforceSOQLReportsDto(BaseDto):
    dashboard_id: int
    widget_ids: Optional[List[int]]
    start_date: date
    end_date: date


class SalesforceCallbackDto(AbstractBaseDto):
    code: str
    state: str


class CompositeSOQLDto(AbstractBaseDto):
    queries: List[Any]
    function: Callable
