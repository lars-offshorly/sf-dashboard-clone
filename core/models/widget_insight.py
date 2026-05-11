from sqlalchemy import ForeignKey, Column, Integer, Text
from sqlalchemy.orm import relationship

from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class WidgetInsight(AuditMixin, Base):
    widget_id = Column(
        Integer,
        ForeignKey(
            "widget.id", name="fk_widget_insight_widget_id", ondelete="SET NULL"
        ),
        index=True,
    )
    data = Column(Text)

    widget = relationship("Widget", back_populates="insights")
