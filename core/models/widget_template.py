from sqlalchemy import (
    Column,
    String,
    Integer,
    ForeignKey,
    Enum,
    Boolean,
    true,
    false,
    Index,
    JSON,
)
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import relationship

from core.common.enum import WidgetTemplateUID
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin, DataMigrationMixin


class WidgetTemplate(Base, AuditMixin, DataMigrationMixin):
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    type_id = Column(
        Integer,
        ForeignKey(
            "widget_type.id", name="fk_widget_template_type_id", ondelete="SET NULL"
        ),
    )
    dashboard_template_id = Column(
        Integer,
        ForeignKey(
            "dashboard_template.id",
            name="fk_dashboard_template_id",
            ondelete="SET NULL",
        ),
    )
    widget_category_id = Column(
        Integer,
        ForeignKey(
            "widget_category.id", name="fk_widget_category_id_id", ondelete="SET NULL"
        ),
    )
    shared_by = Column(Integer)
    parent_id = Column(
        Integer,
        ForeignKey(
            "widget_template.id", name="fk_widget_template_self_id", ondelete="SET NULL"
        ),
    )
    custom_data_sources = Column(postgresql.ARRAY(JSON))  # type: ignore
    icon = Column(String)
    details = Column(String)
    uid = Column(Enum(WidgetTemplateUID))  # type: ignore
    repopulate_fields = Column(Boolean, server_default=true(), default=True)
    is_system_generated = Column(Boolean, server_default=false(), default=False)
    scope = Column(postgresql.ARRAY(String), server_default="{}")  # type: ignore

    type_ = relationship("WidgetType", back_populates="widget_templates")
    dashboard_template = relationship(
        "DashboardTemplate", back_populates="widget_templates"
    )
    widget_category = relationship("WidgetCategory", back_populates="widget_templates")
    datasets = relationship(
        "Dataset",
        back_populates="widget_template",
        primaryjoin="and_(WidgetTemplate.id == Dataset.widget_template_id, Dataset.deleted == False)",
        order_by="Dataset.order.asc()",
    )
    settings = relationship(
        "WidgetSettings", uselist=False, back_populates="widget_template", lazy="joined"
    )
    parameters = relationship(
        "Parameter",
        back_populates="widget_template",
        primaryjoin="and_(WidgetTemplate.id == Parameter.widget_template_id, Parameter.deleted == False)",
        order_by="Parameter.created_at.asc(),Parameter.order.asc()",
    )
    formula = relationship(
        "Formula",
        back_populates="widget_template",
        primaryjoin="and_(WidgetTemplate.id == Formula.widget_template_id, Formula.deleted == False)",
        order_by="Formula.order.asc()",
    )

    children = relationship("WidgetTemplate", back_populates="parent", lazy="dynamic")
    parent = relationship("WidgetTemplate", back_populates="children", remote_side=[id])

    eagers = ["datasets", "parameters", "formula"]

    __table_args__ = (Index("idx_scope", "scope", postgresql_using="gin"),)

    def __str__(self):
        return self.name

    @property
    def is_shared(self) -> bool:
        return bool(self.children.filter(WidgetTemplate.deleted.is_(False)).count())
