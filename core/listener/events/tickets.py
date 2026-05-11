from core.listener.serializers.tickets import (
    QueueCreatedSerializer,
    QueueMemberChangedSerializer,
    QueueWasDeletedSerializer,
)
from core.services.dashboard import get_dashboard_service

TICKETS_EVENTS = {  # pylint: disable=consider-using-namedtuple-or-dataclass
    "queueWasCreated": {
        "serializer": QueueCreatedSerializer,
        "service": get_dashboard_service,
        "action": "handle_queue_created",
    },
    "queueWasDeleted": {
        "serializer": QueueWasDeletedSerializer,
        "service": get_dashboard_service,
        "action": "handle_queue_was_deleted",
    },
    "queueMembersChanged": {
        "serializer": QueueMemberChangedSerializer,
        "service": get_dashboard_service,
        "action": "handle_queue_member_changed",
    },
}
