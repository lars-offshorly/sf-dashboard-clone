from core.listener.serializers.orchestration import (
    UserCreatedSerializer,
    OrganizationCreatedSerializer,
)
from core.services.dashboard_user import get_dashboard_user_service
from core.services.organization import get_organization_service

ORCHESTRATION_EVENTS = {  # pylint: disable=consider-using-namedtuple-or-dataclass
    "userCreated": {
        "serializer": UserCreatedSerializer,
        "service": get_dashboard_user_service,
        "action": "handle_user_created",
    },
    "organizationCreated": {
        "serializer": OrganizationCreatedSerializer,
        "service": get_organization_service,
        "action": "handle_organization_created_updated",
    },
    "organizationUpdated": {
        "serializer": OrganizationCreatedSerializer,
        "service": get_organization_service,
        "action": "handle_organization_created_updated",
    },
}
