from core.common.enum import FilterFieldTypes
from tests import factories
from tests.utils import IntegrationTest


class TestFilterField(IntegrationTest):
    URL = "/api/v1/filter-fields/"

    def test_filter_field_list_success(self, user_client):
        filter_fields = factories.FilterFieldFactory.create_batch(
            3, created_by=user_client.user.id
        )
        response = user_client.get(self.URL)
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(filter_fields)

    def test_filter_field_get_success(self, user_client):
        filter_field = factories.FilterFieldFactory(created_by=user_client.user.id)
        response = user_client.get(self.URL + f"{filter_field.id}/")
        assert response.status_code == 200

    def test_filter_field_create_success(self, user_client):
        data_source = factories.DataSourceFactory()
        response = user_client.post(
            self.URL,
            json={
                "name": "FilterField 1",
                "type": FilterFieldTypes.STATIC.value,
                "dataSourceId": data_source.id,
            },
        )
        assert response.status_code == 200

    def test_filter_field_update_success(self, user_client):
        filter_field = factories.FilterFieldFactory(created_by=user_client.user.id)
        response = user_client.patch(
            self.URL + f"{filter_field.id}/", json={"name": "New Name"}
        )
        assert response.status_code == 200

    def test_filter_field_delete_success(self, user_client):
        filter_field = factories.FilterFieldFactory(created_by=user_client.user.id)
        response = user_client.delete(self.URL + f"{filter_field.id}/")
        assert response.status_code == 200
