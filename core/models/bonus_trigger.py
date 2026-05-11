from sqlalchemy import Enum, Column, Integer, ForeignKey
from sqlalchemy.orm import relationship

from core.common.enum import BonusTriggerTypes, BonusTriggerOperations
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class BonusTrigger(AuditMixin, Base):
    widget_id = Column(
        Integer, ForeignKey("widget.id", name="fk_widget_id", ondelete="CASCADE")
    )
    type = Column(Enum(BonusTriggerTypes), nullable=False)  # type: ignore
    duration_days = Column(Integer)
    condition_days = Column(Integer)
    condition_value = Column(Integer)
    operation = Column(Enum(BonusTriggerOperations), nullable=False)  # type: ignore
    points = Column(Integer)

    widget = relationship("Widget", back_populates="bonus_triggers")
