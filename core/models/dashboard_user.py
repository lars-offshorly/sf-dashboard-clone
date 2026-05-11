from sqlalchemy import Boolean, Column, Enum, ForeignKey, Integer, String, true, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship

from core.common.enum import BaseEnum
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class DashboardTypes(BaseEnum):
    PERSONAL = "personal"
    SHARED_TO_ME = "shared_to_me"
    SHARED_BY_ME = "shared_by_me"


class SharedDashboardRoles(BaseEnum):
    OWNER = "owner"
    MEMBER = "member"
    VIEWER = "viewer"
    GUEST = "guest"


class SharedDashboardStatuses(BaseEnum):
    PENDING = "pending"
    FAILED = "failed"
    ACCEPTED = "accepted"
    DECLINED = "declined"


class DashboardUser(Base, AuditMixin):
    user_id = Column(Integer, nullable=False)
    dashboard_id = Column(
        Integer,
        ForeignKey("dashboard.id", name="fk_dashboard_user_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    dashboard = relationship("Dashboard", back_populates="dashboard_users")
    role = Column(Enum(SharedDashboardRoles), nullable=False)  # type: ignore
    type_ = Column(Enum(DashboardTypes), nullable=False)  # type: ignore
    shared_by = Column(Integer, nullable=False)
    status = Column(
        Enum(SharedDashboardStatuses),  # type: ignore
        nullable=False,
        default=SharedDashboardStatuses.PENDING,
    )
    folder_id = Column(
        Integer,
        ForeignKey("folder.id", name="fk_dashboard_user_folder", ondelete="SET NULL"),
        nullable=True,
        default=None,
        index=True,
    )

    folder = relationship("Folder", back_populates="dashboard_users")
    is_favorite = Column(Boolean, default=False)
    is_default = Column(Boolean, default=False)
    show_suggested_widgets = Column(Boolean, server_default=text("TRUE"), default=True)
    position = Column(Integer)
    module_position = Column(Integer)
    favorite_position = Column(Integer, nullable=True)
    external_data = Column(ARRAY(String), nullable=True)  # type: ignore
    auto_update = Column(Boolean, default=True, server_default=true())

    def __str__(self):
        return f"user_id: {self.user_id}, dashboard_id: {self.dashboard_id}"

    def __repr__(self):
        return self.__str__()
