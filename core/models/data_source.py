from sqlalchemy import Column, String
from sqlalchemy.orm import relationship

from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class DataSource(Base, AuditMixin):
    name = Column(String, nullable=False)
    module = Column(String, nullable=False)
    color = Column(String)

    filter_fields = relationship(
        "FilterField", back_populates="data_source", lazy="joined"
    )
