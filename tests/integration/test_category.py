from tests import factories
from tests.utils import IntegrationTest


class TestCategory(IntegrationTest):
    URL = "/api/v1/categories/"

    def test_category_list_success(self, user_client):
        categories = factories.CategoryFactory.create_batch(
            2, created_by=user_client.user.id
        )
        response = user_client.get(self.URL)
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(categories)

    def test_category_get_success(self, user_client):
        category = factories.CategoryFactory(created_by=user_client.user.id)
        response = user_client.get(f"{self.URL}{category.id}")
        assert response.status_code == 200

    def test_category_create_success(self, user_client):
        response = user_client.post(self.URL, json={"name": "Category 1"})
        assert response.status_code == 200

    def test_category_update_success(self, user_client):
        category = factories.CategoryFactory(created_by=user_client.user.id)
        response = user_client.patch(
            f"{self.URL}{category.id}", json={"name": "Category 2"}
        )
        assert response.status_code == 200

    def test_category_delete_success(self, user_client):
        category = factories.CategoryFactory(created_by=user_client.user.id)
        response = user_client.delete(f"{self.URL}{category.id}")
        assert response.status_code == 200
