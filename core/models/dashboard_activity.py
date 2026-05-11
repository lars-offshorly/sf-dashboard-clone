from sqlalchemy import Integer, ForeignKey, Column, Enum
from sqlalchemy.dialects.postgresql import JSONB

from core.common.enum import BaseEnum
from core.models.commons.database import Base


class DashboardActivityTypes(BaseEnum):
    widget_added = "widget_added"
    widget_deleted = "widget_deleted"
    widget_edited = "widget_edited"
    dashboard_name_was_changed = "dashboard_name_was_changed"
    dashboard_was_shared = "dashboard_was_shared"
    dashboard_was_unshared = "dashboard_was_unshared"


class DashboardActivity(Base):
    dashboard_id = Column(
        Integer,
        ForeignKey("dashboard.id", name="fk_dashboard_id", ondelete="SET NULL"),
        index=True,
    )
    actor_id = Column(Integer, nullable=False)
    activity_type = Column(Enum(DashboardActivityTypes))  # type: ignore
    details = Column(JSONB)
