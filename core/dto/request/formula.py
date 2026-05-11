from typing import List, Optional

from pydantic import Field

from core.common.enum import WidgetFormulaTypes
from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, DataMigrationMixin, FindBase


class WidgetFormulaDto(AbstractBaseDto):
    type_: WidgetFormulaTypes = Field(alias="type")
    value: str
    order: Optional[int] = Field(ge=0)


class SetFormulaRequestDto(AbstractBaseDto):
    formula: List[WidgetFormulaDto]
    widget_id: int
    user_id: Optional[int]


class SetFormulaForWidgetTemplate(AbstractBaseDto):
    formula: List[WidgetFormulaDto]
    widget_template_id: int
    user_id: Optional[int]


class BaseFormulaRequestDto(BaseDto):
    type_: WidgetFormulaTypes = Field(alias="type")
    value: str
    order: Optional[int] = Field(ge=0)


class FormulaForBulkCreateDto(BaseFormulaRequestDto):
    id: int = Field(
        None, description="Used to map related instances during bulk create."
    )


class FormulaRequestDto(BaseFormulaRequestDto):
    widget_id: int


class FormulaForWidgetTemplateRequestDto(BaseFormulaRequestDto):
    widget_template_id: int


class FilterFormulaDto(AbstractBaseDto, FindBase):
    widget_id: int


class FilterFormulaForWidgetTemplateDto(AbstractBaseDto, FindBase):
    widget_template_id: int


class UpdateFormulaDto(BaseDto):
    type_: Optional[WidgetFormulaTypes] = Field(alias="type")
    value: Optional[str]
    order: Optional[int] = Field(ge=0)


class FormulaForWidgetTemplateDto(FormulaRequestDto):
    widget_id: Optional[int]  # type: ignore
    widget_template_id: Optional[int]


class FormulaForDataMigrationDto(
    FormulaForWidgetTemplateRequestDto, DataMigrationMixin
):
    pass
