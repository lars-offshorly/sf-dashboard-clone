from tests import factories
from tests.utils import IntegrationTest


class TestAutoAccept(IntegrationTest):
    URL = "/api/v1/auto-accept/"

    def test_auto_accept_get_success(self, user_client):
        auto_accept = factories.AutoAcceptFactory(user_id=user_client.user.id)
        response = user_client.get(self.URL)
        assert response.status_code == 200

    def test_auto_accept_create_success(self, user_client):
        response = user_client.post(self.URL, json={"userId": user_client.user.id})
        assert response.status_code == 200

    def test_auto_accept_update_success(self, user_client):
        auto_accept = factories.AutoAcceptFactory(user_id=user_client.user.id)
        response = user_client.patch(self.URL, json={"autoAcceptAll": True})
        assert response.status_code == 200
