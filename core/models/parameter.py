from sqlalchemy import Column, Date, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship

from core.common.enum import ParameterSortTypes
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin, DataMigrationMixin


class Parameter(Base, AuditMixin, DataMigrationMixin):
    name = Column(String)
    fields = Column(ARRAY(String))  # type: ignore
    field_titles = Column(ARRAY(String))  # type: ignore
    filter_type = Column(String)
    display_name = Column(String)
    parameter_type = Column(String)
    order = Column(Integer)
    widget_id = Column(
        Integer,
        ForeignKey("widget.id", name="fk_widget_parameter_id", ondelete="CASCADE"),
        index=True,
    )
    widget_template_id = Column(
        Integer,
        ForeignKey(
            "widget_template.id", name="fk_widget_template_id", ondelete="CASCADE"
        ),
    )
    filter_id = Column(String)
    number_min = Column(Float)
    number_max = Column(Float)
    number_interval = Column(Float)
    date_from = Column(Date)
    date_to = Column(Date)
    date_interval = Column(String)
    sort_type = Column(Enum(ParameterSortTypes))  # type: ignore

    widget = relationship("Widget", back_populates="parameters")
    widget_template = relationship("WidgetTemplate", back_populates="parameters")

    def __str__(self):
        return f"widget_id: {self.widget_id}"
