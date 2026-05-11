from sqlalchemy import Column, Enum
from sqlalchemy.orm import Relationship
from sqlalchemy.dialects.postgresql import JSON

from core.common.enum import Integrations
from core.models.commons.database import Base
from core.models.commons.mixins import AuditMixin


class IntegrationCredentials(Base, AuditMixin):
    integration = Column(Enum(Integrations))  # type:ignore
    credentials = Column(JSON, server_default="{}")  # type:ignore

    dashboards = Relationship(
        "Dashboard", back_populates="integration_credentials"
    )  # type:ignore
