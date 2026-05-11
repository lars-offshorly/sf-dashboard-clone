import datetime
from typing import List, Dict, Optional

from pydantic import root_validator, Field

from core.dto import AbstractBaseDto


class SOQLGroupByResponseItemDto(AbstractBaseDto):
    group_name: Optional[str]
    value: Optional[float]
    date: Optional[datetime.date]

    @root_validator(pre=True)
    def build_date(cls, values: dict):
        if "year" in values and "month" in values:
            month, year, day = values["month"], values["year"], values.get("day", 1)
            date = datetime.date(year, month, day)
            values.setdefault("date", date)
            values.setdefault("group_name", "Total")

        if values.get("group_name") is None:
            values["group_name"] = ""

        if "group_value" in values:
            values.setdefault("value", values["group_value"])
        return values


class SOQLNumericResponseDto(AbstractBaseDto):
    value: Optional[float]


class SalesforceSOQLReportsResponseDto(AbstractBaseDto):
    widget_responses: Dict[
        str, List[SOQLGroupByResponseItemDto] | SOQLNumericResponseDto
    ]
