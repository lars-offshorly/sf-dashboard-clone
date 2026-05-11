from typing import Dict, List, Optional

from core.common.enum import QueueMemberRoles
from core.listener.serializers.base import BaseSerializer


class PermissionsSerializer(BaseSerializer):
    view_tickets: Optional[str]


class MemberSerializer(BaseSerializer):
    user_id: int
    role: QueueMemberRoles
    permissions: Optional[PermissionsSerializer]


class BaseQueueEventSerializer(BaseSerializer):
    message_type: str
    queue_id: int
    organisation_id: Optional[int]


class QueueCreatedSerializer(BaseQueueEventSerializer):
    name: Optional[str]
    participants: List[MemberSerializer]


class QueueMemberChangedSerializer(BaseQueueEventSerializer):
    ticket_ids: Optional[List[str]]
    members: Dict[str, List[MemberSerializer]]


class QueueWasDeletedSerializer(BaseQueueEventSerializer):
    name: Optional[str]
    deleted_by: Optional[int]
    force: Optional[bool]
