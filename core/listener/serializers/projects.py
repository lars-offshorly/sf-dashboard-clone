from datetime import datetime
from typing import Any, Dict, List, Optional, Union

from pydantic import validator

from core.listener.serializers.base import BaseSerializer


class ProjectSerializer(BaseSerializer):
    id: str
    belongs_to: int
    assigned_to: Optional[Union[List[int], str]]
    name: Optional[str]

    @validator("assigned_to")
    @classmethod
    def convert_to_list_int(cls, value) -> Optional[list[int]]:
        if value and isinstance(value, str):
            return [int(i) for i in value.replace(" ", "").split(",")]
        return list(value)


class ProjectActivitySerializer(BaseSerializer):
    activity_type: str
    project_id: str
    actor: int
    associated_users: Optional[list[int]] = []
    details: dict[str, Any]
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
