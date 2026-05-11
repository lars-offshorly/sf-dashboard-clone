from sqlalchemy import Column, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from core.common.enum import WidgetFormulaTypes
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin, DataMigrationMixin


class Formula(Base, AuditMixin, DataMigrationMixin):
    type_ = Column(Enum(WidgetFormulaTypes))  # type: ignore
    value = Column(String)
    order = Column(Integer, nullable=True)
    widget_id = Column(
        Integer,
        ForeignKey("widget.id", name="fk_widget_formula_id", ondelete="CASCADE"),
        index=True,
    )
    widget_template_id = Column(
        Integer,
        ForeignKey(
            "widget_template.id", name="fk_widget_template_id", ondelete="CASCADE"
        ),
    )

    widget = relationship("Widget", back_populates="formula")
    widget_template = relationship("WidgetTemplate", back_populates="formula")

    eagers = ["widget"]

    def __str__(self):
        return f"widget_id: {self.widget_id}"
