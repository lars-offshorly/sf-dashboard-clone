from sqlalchemy import Column, Integer, Date, ForeignKey
from sqlalchemy.orm import relationship

from core.models.commons.database import Base


class LeaderboardResult(Base):
    user_id = Column(Integer)
    widget_id = Column(  # type: ignore
        ForeignKey("widget.id", ondelete="CASCADE", name="fk_widget_id"), nullable=False
    )
    date = Column(Date, nullable=False)
    rank = Column(Integer)
    points = Column(Integer)

    widget = relationship("Widget", back_populates="leaderboard_results")
