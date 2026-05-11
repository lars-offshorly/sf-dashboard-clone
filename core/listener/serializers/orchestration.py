from datetime import datetime
from typing import Optional, List

from pydantic import Field

from core.listener.serializers.base import BaseSerializer


class UserCreatedSerializer(BaseSerializer):
    user_id: int
    email: Optional[str]
    username: Optional[str]
    created_at: Optional[datetime]
    roles: Optional[List[str]]


class OrganizationCreatedSerializer(BaseSerializer):
    id: int
    slug: str
    name: str
    schema_name: str = Field(..., regex="^[a-z][a-z0-9_]{0,62}$")
