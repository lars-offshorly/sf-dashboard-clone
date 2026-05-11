from sqlalchemy import Column, Integer, ForeignKey, Date
from sqlalchemy.orm import relationship

from core.models.commons.database import Base


class BonusPoints(Base):
    trigger_id = Column(
        Integer,
        ForeignKey("bonus_trigger.id", name="fk_bonus_trigger_id", ondelete="SET NULL"),
    )
    widget_id = Column(
        Integer,
        ForeignKey("widget.id", name="fk_widget_id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id = Column(Integer, nullable=False)
    points = Column(Integer, nullable=False)
    end_date = Column(Date, nullable=False)

    trigger = relationship("BonusTrigger")

    eagers = ["trigger"]
