from sqlalchemy import ARRAY, Boolean, Column, Enum, ForeignKey, Integer, String
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import relationship

from core.common.enum import DashboardModules, DashboardTemplateUID, Integrations
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin, DataMigrationMixin


class DashboardTemplate(Base, AuditMixin, DataMigrationMixin):
    name = Column(String)
    color = Column(String)
    category_id = Column(
        Integer,
        ForeignKey("category.id", name="fk_dashboard_template_id", ondelete="SET NULL"),
    )
    useful_for = Column(ARRAY(String), nullable=True)  # type: ignore
    scope = Column(postgresql.ARRAY(String), server_default="{}")  # type: ignore
    module = Column(Enum(DashboardModules), default=DashboardModules.dashboards)  # type: ignore

    category = relationship("Category", back_populates="dashboard_templates")
    dashboards = relationship(
        "Dashboard",
        back_populates="dashboard_template",
        primaryjoin="and_(DashboardTemplate.id == Dashboard.dashboard_template_id, Dashboard.deleted == False)",
    )
    widget_templates = relationship(
        "WidgetTemplate",
        back_populates="dashboard_template",
        primaryjoin="and_(DashboardTemplate.id == WidgetTemplate.dashboard_template_id, WidgetTemplate.deleted == False)",
    )
    uid = Column(Enum(DashboardTemplateUID))  # type: ignore
    integration = Column(Enum(Integrations))  # type: ignore

    def __str__(self):
        return self.name
