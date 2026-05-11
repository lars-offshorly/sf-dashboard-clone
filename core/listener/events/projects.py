from core.listener.serializers.projects import (
    ProjectActivitySerializer,
    ProjectSerializer,
)
from core.services.dashboard import get_dashboard_service

PROJECTS_EVENTS = {  # pylint: disable=consider-using-namedtuple-or-dataclass
    "projectCreated": {
        "serializer": ProjectSerializer,
        "service": get_dashboard_service,
        "action": "handle_project_created",
    },
    "projectActivity": {
        "serializer": ProjectActivitySerializer,
        "service": get_dashboard_service,
        "action": "handle_project_activity",
    },
}
