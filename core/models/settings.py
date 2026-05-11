from sqlalchemy import Column, String, JSON

from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class Settings(AuditMixin, Base):
    name = Column(String, unique=True, nullable=False)
    value = Column(JSON)
