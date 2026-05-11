from datetime import datetime
from typing import Optional, Union

from pydantic import root_validator

from core.common.enum import WeavesAggregateOperators
from core.dto import AbstractBaseDto
from core.exceptions import ValidationError


class WeavesSheetSourceDto(AbstractBaseDto):
    results_column_index: int
    participants_column_index: int


class WeavesFormSourceDto(AbstractBaseDto):
    results_form_field_id: str
    participants_form_field_id: str


class WeavesSourceDto(AbstractBaseDto):
    worksheet_id: str
    sheet: Optional[WeavesSheetSourceDto]
    form: Optional[WeavesFormSourceDto]
    operator: WeavesAggregateOperators

    def dict(self, *args, **kwargs):
        if self.operator and isinstance(self.operator, WeavesAggregateOperators):
            self.operator = self.operator.value
        return super().dict(*args, **kwargs)

    @root_validator
    def form_or_sheet(cls, values):
        if values.get("sheet") and values.get("form"):
            raise ValidationError(detail="'sheet' or 'form' are mutually exclusive")
        return values


class WeavesSheetCellDto(AbstractBaseDto):
    id: str
    worksheet_id: str
    x_position: int
    y_position: int
    value: Union[float, str]
    created_at: datetime
    updated_at: Optional[datetime]


class WeavesFormCellDto(AbstractBaseDto):
    column_id: str
    response: Union[float, str]
    author: Union[int, str]
    created_at: datetime
