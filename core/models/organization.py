from sqlalchemy import Column, String

from core.models.commons.database import Base
from core.util.tenant_utils import TenantMixin


class Organization(TenantMixin, Base):
    name = Column(String(255))
    slug = Column(String(255), unique=True)
