from tests import factories
from tests.utils import IntegrationTest


class TestDataSource(IntegrationTest):
    URL = "/api/v1/data-sources/"

    def test_data_source_list_success(self, user_client):
        data_sources = factories.DataSourceFactory.create_batch(
            3, created_by=user_client.user.id
        )
        response = user_client.get(self.URL)
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(data_sources)

    def test_data_source_get_success(self, user_client):
        data_source = factories.DataSourceFactory(created_by=user_client.user.id)
        response = user_client.get(self.URL + f"{data_source.id}/")
        assert response.status_code == 200

    def test_data_source_create_success(self, user_client):
        response = user_client.post(
            self.URL,
            json={"name": "DataSource 1", "color": "blue", "module": "Tickets"},
        )
        assert response.status_code == 200

    def test_data_source_update_success(self, user_client):
        data_source = factories.DataSourceFactory(created_by=user_client.user.id)
        response = user_client.patch(
            self.URL + f"{data_source.id}/", json={"name": "New Name"}
        )
        assert response.status_code == 200

    def test_data_source_delete_success(self, user_client):
        data_source = factories.DataSourceFactory(created_by=user_client.user.id)
        response = user_client.delete(self.URL + f"{data_source.id}/")
        assert response.status_code == 200
