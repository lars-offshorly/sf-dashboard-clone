from core.common.enum import ProviderEnum
from core.conf import settings
from core.exceptions import ValidationError
from core.services.domain.modules.base_client import BaseClient, StaticTokenClient


class DataFormulationClient(StaticTokenClient):
    type_: ProviderEnum = ProviderEnum.DATA_FORMULATION
    BASE_URL: str = settings.DATA_FORMULATION_API_BASE_URL  # type: ignore

    def send_graphql_request(self, graphql_query: str):
        response = self.send_request(
            method="POST", url="/graphql/", json={"query": graphql_query}
        )
        return self.process_data(response)

    def send_graphql_download_request(self, graphql_query: str):
        response = self.send_request(
            method="POST",
            url="/graphql/",
            json={"query": graphql_query},
            headers=self.get_default_headers() | {"X-Response-Format": "csv"},
        )
        return self.process_data(response)

    def process_data(self, data, *args, **kwargs):
        if "errors" in data:
            raise ValidationError(detail="Incorrect GraphQL query.")
        return data
