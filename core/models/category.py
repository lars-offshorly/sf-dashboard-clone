from sqlalchemy import Column, String
from sqlalchemy.orm import relationship

from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin, DataMigrationMixin


class Category(Base, AuditMixin, DataMigrationMixin):
    name = Column(String)

    dashboard_templates = relationship("DashboardTemplate", back_populates="category")
    widget_category = relationship(
        "WidgetCategory", uselist=False, back_populates="category", lazy="joined"
    )

    def __str__(self):
        return self.name
