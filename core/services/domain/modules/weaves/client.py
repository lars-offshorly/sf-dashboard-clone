from core.common.enum import ProviderEnum
from core.conf import settings
from core.services.domain.modules.base_client import StaticTokenClient


class WeavesClient(StaticTokenClient):
    type_: ProviderEnum = ProviderEnum.WEAVES
    BASE_URL: str = settings.WEAVES_API_BASE_URL  # type: ignore

    def list_worksheet_cells(self, worksheet_id: str):
        return self.send_request(
            "GET",
            f"/api/v1/spreadsheets/cells?perPage=20000&worksheetId={worksheet_id}",
        )

    def list_form_responses(self, worksheet_id: str, per_page: int = 100):
        return self.send_request(
            "GET",
            f"/api/v1/forms/responses?worksheetId={worksheet_id}&perpage={per_page}",
        )

    def retrieve_total_responses(self, worksheet_id: str):
        return self.send_request(
            "GET", f"/api/v1/forms/total-responses?worksheetId={worksheet_id}"
        )

    def process_data(self, data, *args, **kwargs):
        return data
