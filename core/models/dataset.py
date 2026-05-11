from sqlalchemy import JSON, Column, Date, Enum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship

from core.common.enum import Modules
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin, DataMigrationMixin


class Dataset(Base, AuditMixin, DataMigrationMixin):
    name = Column(String, nullable=False)
    color = Column(String)
    color_type = Column(String)
    abbreviation = Column(String)
    data_source = Column(String, nullable=False)
    sub_collection = Column(String)
    filters = Column(JSON)
    module = Column(Enum(Modules), nullable=False)  # type: ignore
    order = Column(Integer)
    widget_id = Column(
        Integer,
        ForeignKey("widget.id", name="fk_widget_id", ondelete="SET NULL"),
        index=True,
    )
    widget_template_id = Column(
        Integer,
        ForeignKey(
            "widget_template.id", name="fk_widget_template_id", ondelete="SET NULL"
        ),
    )
    operation = Column(String)
    start_date = Column(Date)
    end_date = Column(Date)
    collection = Column(String)
    condition_points = Column(Integer)  # for leaderboards
    range = Column(ARRAY(Integer))  # type: ignore
    graphql_query = Column(String)
    weaves_source = Column(JSON)
    as_of_date = Column(Date)

    widget = relationship("Widget", back_populates="datasets")
    widget_template = relationship("WidgetTemplate", back_populates="datasets")

    def __str__(self):
        return self.name
