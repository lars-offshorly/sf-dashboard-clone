from sqlalchemy import Boolean, Column, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from core.common.enum import FilterFieldTypes
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class FilterField(Base, AuditMixin):
    name = Column(String, nullable=False)
    type_ = Column(Enum(FilterFieldTypes), nullable=False)  # type: ignore
    data_source_id = Column(
        Integer,
        ForeignKey("data_source.id", name="fk_data_source_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    all_true = Column(Boolean)
    backend_source = Column(String)

    data_source = relationship("DataSource", back_populates="filter_fields")
