from sqlalchemy import ARRAY, Boolean, Column, Integer

from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class AutoAccept(Base, AuditMixin):
    user_id = Column(Integer, nullable=False, unique=True)
    auto_accept_all = Column(Boolean, nullable=False, default=False)
    accept_from = Column(ARRAY(Integer), nullable=False, default=[])  # type: ignore

    def __str__(self):
        return self.user_id
