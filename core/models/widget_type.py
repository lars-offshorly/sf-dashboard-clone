from sqlalchemy import Column, Enum, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship

from core.common.enum import DashboardModules
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin, DataMigrationMixin


class WidgetType(Base, AuditMixin, DataMigrationMixin):
    name = Column(String, unique=True)
    icon = Column(String)
    modules = Column(  # type: ignore
        ARRAY(Enum(DashboardModules)),
        server_default='{"hr_hub", "projects", "tickets", "weaves", "dashboards"}',
    )

    widgets = relationship("Widget", back_populates="type_")
    widget_templates = relationship("WidgetTemplate", back_populates="type_")

    def __str__(self):
        return self.name
