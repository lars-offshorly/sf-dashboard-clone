from typing import Dict, Any, Optional

from fastapi import Query
from pydantic import Field

from core.common.enum import Integrations
from core.dto.base.dto import FindBase, BaseDto


class FilterIntegrationCredentialsDto(FindBase):
    created_by: Optional[int] = Field(Query(None, include_in_schema=False))


class IntegrationCredentialsDto(BaseDto):
    created_by: int
    credentials: Dict[str, Any]
    integration: Integrations = Integrations.SALESFORCE
