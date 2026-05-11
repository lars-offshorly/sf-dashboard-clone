from tests import factories
from tests.utils import IntegrationTest


class TestIntegrationCredentials(IntegrationTest):
    URL = "/api/v1/integration-credentials/"

    def test_integration_credentials_get_success(self, user_client):
        credentials = factories.IntegrationCredentialsFactory.create_batch(
            3, created_by=user_client.user.id
        )
        response = user_client.get(self.URL)
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(credentials)

    def test_integration_credentials_delete_success(self, user_client):
        credentials = factories.IntegrationCredentialsFactory(
            created_by=user_client.user.id
        )
        response = user_client.delete(f"{self.URL}{credentials.id}")
        assert response.status_code == 200
