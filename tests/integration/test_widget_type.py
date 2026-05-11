from tests import factories
from tests.utils import IntegrationTest


class TestWidgetType(IntegrationTest):
    URL = "/api/v1/widget_types/"

    def test_widget_type_list_success(self, user_client):
        widget_types = factories.WidgetTypeFactory.create_batch(
            3, created_by=user_client.user.id
        )
        response = user_client.get(self.URL)
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(widget_types)

    def test_widget_type_get_success(self, user_client):
        widget_type = factories.WidgetTypeFactory(created_by=user_client.user.id)
        response = user_client.get(self.URL + f"{widget_type.id}/")
        assert response.status_code == 200

    def test_widget_type_create_success(self, user_client):
        response = user_client.post(
            self.URL,
            json={"name": "WidgetType 1", "icon": "numbersColored"},
        )
        assert response.status_code == 200

    def test_widget_type_update_success(self, user_client):
        widget_type = factories.WidgetTypeFactory(created_by=user_client.user.id)
        response = user_client.patch(
            self.URL + f"{widget_type.id}/", json={"name": "New Name"}
        )
        assert response.status_code == 200

    def test_widget_type_delete_success(self, user_client):
        widget_type = factories.WidgetTypeFactory(created_by=user_client.user.id)
        response = user_client.delete(self.URL + f"{widget_type.id}/")
        assert response.status_code == 200
