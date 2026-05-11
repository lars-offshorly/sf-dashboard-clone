from sqlalchemy import Column, ForeignKey, Integer, UniqueConstraint

from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class UserSettings(Base, AuditMixin):
    id = None  # type: ignore
    user_id = Column(Integer, primary_key=True)
    current_dashboard_id = Column(
        Integer,
        ForeignKey("dashboard.id", name="fk_user_dashboard_id", ondelete="SET NULL"),
        nullable=True,
    )

    __table_args__ = (UniqueConstraint("user_id", name="user_settings_user_id"),)

    def __str__(self):
        return f"{self.user_id}"
