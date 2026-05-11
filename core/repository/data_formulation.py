from typing import Any, Dict


from core.conf import settings
from core.dto.common.organization import Organization as OrganizationDto
from core.models.organization import Organization
from core.services.domain.modules.data_formulation.client import DataFormulationClient


class DataFormulationRepository:
    def __init__(self, data_formulation_client: DataFormulationClient):
        self.client = data_formulation_client

    def get_graphql_response(self, query: str) -> dict[str, Any]:
        return self.client.send_graphql_request(query)

    def get_datasets_response(self, datasets) -> Dict[str, Any]:
        merged_gql_query = self._merge_graphql_queries(
            [d.graphql_query for d in datasets]
        )
        return self.get_graphql_response(merged_gql_query).get("data", {})

    def get_datasets_download_task_id(self, datasets):
        merged_gql_query = self._merge_graphql_queries(
            [d.graphql_query for d in datasets]
        )
        download_task_id = self.client.send_graphql_download_request(merged_gql_query)[
            "data"
        ]["items"][0]["id"]
        return download_task_id

    def _merge_graphql_queries(self, queries):
        return "{" + " ".join(query.strip("{}") for query in queries) + "}"


def get_data_formulation_repository(
    organization: Organization | OrganizationDto,
) -> DataFormulationRepository:
    client = DataFormulationClient(
        token=settings.DATA_FORMULATION_TOKEN, slug=organization.slug  # type: ignore
    )
    return DataFormulationRepository(client)
