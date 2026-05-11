from sqlalchemy import Column, Integer, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import JSONB

from core.common.enum import BaseEnum
from core.models.commons.database import Base


class WidgetActivityTypes(BaseEnum):
    widget_added = "widget_added"
    widget_edited = "widget_edited"
    settings_edited = "settings_edited"
    dataset_added = "dataset_added"
    dataset_edited = "dataset_edited"
    dataset_deleted = "dataset_deleted"
    parameter_added = "parameter_added"
    parameter_deleted = "parameter_deleted"
    parameter_edited = "parameter_edited"
    formula_added = "formula_added"
    formula_edited = "formula_edited"
    formula_deleted = "formula_deleted"
    formula_variable_added = "formula_variable_added"
    formula_number_added = "formula_number_added"
    formula_operator_added = "formula_operator_added"
    formula_variable_deleted = "formula_variable_deleted"
    formula_number_deleted = "formula_number_deleted"
    formula_operator_deleted = "formula_operator_deleted"
    bonus_trigger_added = "bonus_trigger_added"
    bonus_trigger_edited = "bonus_trigger_edited"
    bonus_trigger_deleted = "bonus_trigger_deleted"
    filter_added = "filter_added"
    filter_edited = "filter_edited"
    filter_deleted = "filter_deleted"
    chart_type_edited = "chart_type_edited"


class WidgetActivity(Base):
    widget_id = Column(
        Integer,
        ForeignKey("widget.id", name="fk_widget_id", ondelete="SET NULL"),
        index=True,
    )
    actor_id = Column(Integer, nullable=False)
    activity_type = Column(Enum(WidgetActivityTypes))  # type: ignore
    details = Column(JSONB)
