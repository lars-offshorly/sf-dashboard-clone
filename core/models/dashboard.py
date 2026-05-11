from sqlalchemy import Boolean, Column, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from core.common.enum import DashboardModules, RelationTypes, Integrations
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class Dashboard(Base, AuditMixin):
    name = Column(String)
    color = Column(String)
    module = Column(Enum(DashboardModules), default=DashboardModules.dashboards)  # type: ignore
    relation_id = Column(String)
    relation_type = Column(Enum(RelationTypes))  # type: ignore
    dashboard_template_id = Column(
        Integer,
        ForeignKey(
            "dashboard_template.id",
            name="fk_dashboard_template_id",
            ondelete="SET NULL",
        ),
    )
    integration = Column(Enum(Integrations))  # type: ignore
    integration_credentials_id = Column(
        Integer,
        ForeignKey(
            "integration_credentials.id",
            name="fk_integration_credentials_id",
            ondelete="SET NULL",
        ),
        index=True,
    )

    dashboard_users = relationship("DashboardUser", back_populates="dashboard")
    dashboard_template = relationship("DashboardTemplate", back_populates="dashboards")
    integration_credentials = relationship(
        "IntegrationCredentials",
        back_populates="dashboards",
        primaryjoin="and_(Dashboard.integration_credentials_id == IntegrationCredentials.id, IntegrationCredentials.deleted == False)",
    )
    widgets = relationship(
        "Widget",
        back_populates="dashboard",
        primaryjoin="and_(Dashboard.id == Widget.dashboard_id, Widget.deleted == False)",
    )
    edit_session = relationship(
        "EditSession", back_populates="dashboard", uselist=False
    )

    eagers = ["integration_credentials"]

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.__str__()
