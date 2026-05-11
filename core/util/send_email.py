from typing import List


from core.conf import settings
from core.dto.common.organization import Organization as OrganizationDto
from core.models import Organization
from core.services.domain.modules.orchestration.client import OrchestrationClient


def send_share_dashboard_emails(
    users: List[int], organization: Organization | OrganizationDto
) -> None:
    try:
        client = OrchestrationClient(settings.ORCHESTRATION_TOKEN, organization.slug)  # type: ignore
        subject = "Dashboard sharing"
        message = "You have a shared dashboard."
        client.send_email(users=users, subject=subject, message=message)
    except Exception:  # pylint: disable=broad-exception-caught
        pass
