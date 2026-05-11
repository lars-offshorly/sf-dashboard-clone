from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    ForeignKey,
    Integer,
    String,
    Enum,
    Index,
    Date,
    literal,
    case,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property

from core.common.enum import LeaderboardRankingRules
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin, DataMigrationMixin
from core.util.datetime import now


class WidgetSettings(Base, AuditMixin, DataMigrationMixin):
    height = Column(Integer, nullable=False)
    width = Column(Integer, nullable=False)
    font_family = Column(String)
    font_style = Column(String)
    format = Column(String)
    alignment = Column(String)
    show_time_period = Column(Boolean)
    show_comparison_rate = Column(Boolean)
    x_axis = Column(Integer)
    y_axis = Column(Integer)
    decimal = Column(Integer)
    currency = Column(String)
    chart_type = Column(String)
    chart_legend_position = Column(String)
    chart_legend_symbol = Column(String)
    chart_show_details = Column(ARRAY(String))  # type: ignore
    chart_x_axis_position = Column(String)
    chart_x_axis_min_value_type = Column(String)
    chart_x_axis_min_value = Column(Integer)
    chart_x_axis_max_value_type = Column(String)
    chart_x_axis_max_value = Column(Integer)
    chart_y_axis_min_value_type = Column(String)
    chart_y_axis_min_value = Column(Integer)
    chart_y_axis_max_value_type = Column(String)
    chart_y_axis_max_value = Column(Integer)
    chart_x_axis_interval = Column(Integer)
    chart_y_axis_interval = Column(Integer)
    list_column_number = Column(Integer)
    list_column_width = Column(Integer)
    list_column_auto = Column(Boolean)
    list_hide_column = Column(ARRAY(String))  # type: ignore
    list_column_font = Column(String)
    list_column_size = Column(Integer)
    list_column_font_size = Column(String)
    list_column_style = Column(String)
    list_column_color_type = Column(String)
    list_column_color = Column(String)
    list_body_color_type = Column(String)
    list_body_color = Column(String)
    list_body_font = Column(String)
    list_body_size = Column(String)
    list_body_style = Column(String)
    list_full_table = Column(Boolean)
    chart_series = Column(ARRAY(JSON))  # type: ignore
    chart_y_axis_position = Column(ARRAY(JSON))  # type: ignore
    column_formats = Column(ARRAY(JSON))  # type: ignore
    font_size = Column(String)
    show_events = Column(Boolean)
    show_details = Column(Boolean)
    participants = Column(ARRAY(Integer))  # type: ignore
    leaderboard_ranking_rule = Column(Enum(LeaderboardRankingRules))  # type: ignore
    is_leaderboard_bonus_triggers_enabled = Column(Boolean)
    start_date = Column(Date)
    end_date = Column(Date)
    time_period_filters = Column(ARRAY(JSON))  # type: ignore

    widget_id = Column(
        Integer,
        ForeignKey("widget.id", name="fk_widget_id", ondelete="CASCADE"),
        index=True,
    )
    widget_template_id = Column(
        Integer,
        ForeignKey(
            "widget_template.id", name="fk_widget_template_id", ondelete="CASCADE"
        ),
    )

    widget = relationship("Widget", back_populates="settings")
    widget_template = relationship("WidgetTemplate", back_populates="settings")

    __table_args__ = (
        Index("idx_participants", "participants", postgresql_using="gin"),
    )

    @hybrid_property
    def status(self):
        today = now().date()
        if not self.start_date or today < self.start_date:
            return "Not Started"
        if today >= self.start_date and (
            self.end_date is None or (today < self.end_date)
        ):
            return "Ongoing"
        return "Completed"

    @status.expression  # type: ignore
    def status(cls):
        today = literal(now().date())
        return case(
            (
                cls.start_date.is_(None) | (today < cls.start_date),
                literal("Not Started"),
            ),
            (
                (
                    (today >= cls.start_date)
                    & (cls.end_date.is_(None) | (today < cls.end_date))
                ),
                literal("Ongoing"),
            ),
            else_=literal("Completed"),
        )

    def __str__(self):
        return f"widget_id: {self.widget_id}"
