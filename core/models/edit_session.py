import datetime

from sqlalchemy import Column, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property

from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class EditSession(AuditMixin, Base):
    editor_id = Column(Integer)
    requestor_id = Column(Integer)
    dashboard_id = Column(
        Integer, ForeignKey("dashboard.id", name="fk_dashboard_id"), index=True
    )

    dashboard = relationship("Dashboard", back_populates="edit_session", uselist=False)

    __table_args__ = (
        UniqueConstraint("dashboard_id", name="unique_edit_session_dashboard_id"),
    )

    @hybrid_property
    def is_locked(self):
        now = datetime.datetime.utcnow()
        if self.editor_id and now - self.updated_at <= datetime.timedelta(minutes=30):
            return True
        return False
