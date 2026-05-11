from typing import List, Dict

from core.conf import settings
from core.dto.common.organization import Organization as OrganizationDto
from core.models import Organization
from core.services.domain.modules import WeavesClient


class WeavesRepository:
    def __init__(self, client: WeavesClient):
        self.client = client

    def get_worksheet_column_cells(
        self, worksheet_id, y_positions: List[int]
    ) -> List[Dict]:
        response = self.client.list_worksheet_cells(worksheet_id)
        return [
            x for x in response.get("data", {}) if x.get("yPosition") in y_positions
        ]

    def get_form_responses(self, worksheet_id) -> List[Dict]:
        per_page = self.client.retrieve_total_responses(worksheet_id).get("total")
        form_responses = self.client.list_form_responses(worksheet_id, per_page).get(
            "data", []
        )
        return form_responses


def get_weaves_repository(
    organization: Organization | OrganizationDto,
) -> WeavesRepository:
    weaves_client = WeavesClient(settings.WEAVES_TOKEN, organization.slug)  # type: ignore
    return WeavesRepository(weaves_client)
