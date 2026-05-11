from sqlalchemy import Column, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class Folder(Base, AuditMixin):
    name = Column(String)
    color = Column(String)
    position = Column(Integer)

    dashboard_users = relationship(
        "DashboardUser",
        back_populates="folder",
        primaryjoin="and_(Folder.id == DashboardUser.folder_id, DashboardUser.deleted == False)",
    )

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.__str__()
