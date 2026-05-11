from sqlalchemy import Column, Enum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship

from core.common.enum import DashboardModules
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin, DataMigrationMixin


class WidgetCategory(Base, AuditMixin, DataMigrationMixin):
    name = Column(String)
    category_id = Column(
        Integer,
        ForeignKey(
            "category.id", name="fk_widget_template_category_id", ondelete="SET NULL"
        ),
        index=True,
    )
    order = Column(Integer)
    modules = Column(  # type: ignore
        ARRAY(Enum(DashboardModules)),
        server_default='{"hr_hub", "projects", "tickets", "weaves", "dashboards"}',
    )

    widget_templates = relationship("WidgetTemplate", back_populates="widget_category")
    category = relationship("Category", back_populates="widget_category")

    def __str__(self):
        return self.name
