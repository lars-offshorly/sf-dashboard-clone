from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, false, Enum, JSON
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship

from core.common.enum import WidgetTemplateUID
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class Widget(Base, AuditMixin):
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    order = Column(Integer, nullable=False)
    type_id = Column(
        Integer,
        ForeignKey("widget_type.id", name="fk_widget_type_id", ondelete="SET NULL"),
    )
    dashboard_id = Column(
        Integer,
        ForeignKey("dashboard.id", name="fk_dashboard_id", ondelete="SET NULL"),
        index=True,
    )
    repopulate_fields = Column(Boolean, server_default=false(), default=False)
    is_system_generated = Column(Boolean, server_default=false(), default=False)
    widget_template_uid = Column(Enum(WidgetTemplateUID), nullable=True)  # type: ignore
    is_leaderboard_root = Column(Boolean)
    parent_id = Column(
        Integer,
        ForeignKey("widget.id", name="fk_widget_self_id", ondelete="SET NULL"),
    )
    custom_data_sources = Column(ARRAY(JSON))  # type: ignore

    type_ = relationship("WidgetType", back_populates="widgets")
    dashboard = relationship("Dashboard", back_populates="widgets")
    datasets = relationship(
        "Dataset",
        back_populates="widget",
        primaryjoin="and_(Widget.id == Dataset.widget_id, Dataset.deleted == False)",
        order_by="Dataset.order.asc()",
    )
    settings = relationship(
        "WidgetSettings", uselist=False, back_populates="widget", lazy="joined"
    )
    parameters = relationship(
        "Parameter",
        back_populates="widget",
        primaryjoin="and_(Widget.id == Parameter.widget_id, Parameter.deleted == False)",
        order_by="Parameter.created_at.asc(),Parameter.order.asc()",
    )
    formula = relationship(
        "Formula",
        back_populates="widget",
        primaryjoin="and_(Widget.id == Formula.widget_id, Formula.deleted == False)",
        order_by="Formula.order.asc()",
    )
    insights = relationship(
        "WidgetInsight",
        back_populates="widget",
        primaryjoin="and_(Widget.id == WidgetInsight.widget_id, WidgetInsight.deleted == False)",
    )
    bonus_triggers = relationship(
        "BonusTrigger",
        back_populates="widget",
        primaryjoin="and_(Widget.id == BonusTrigger.widget_id, BonusTrigger.deleted == False)",
    )
    leaderboard_results = relationship(
        "LeaderboardResult",
        back_populates="widget",
        primaryjoin="and_(Widget.id == LeaderboardResult.widget_id, LeaderboardResult.deleted == False)",
        order_by="LeaderboardResult.date.asc(), LeaderboardResult.user_id.asc()",
    )
    children = relationship("Widget", back_populates="parent", lazy="dynamic")
    parent = relationship("Widget", back_populates="children", remote_side=[id])

    eagers = ["datasets", "parameters", "formula", "settings", "bonus_triggers"]

    def __str__(self):
        return self.name
