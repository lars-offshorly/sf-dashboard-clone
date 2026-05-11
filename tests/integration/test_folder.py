from tests import factories
from tests.utils import IntegrationTest


class TestFolder(IntegrationTest):
    URL = "/api/v1/folders/"

    def test_folder_list_success(self, user_client):
        folders = factories.FolderFactory.create_batch(
            3, created_by=user_client.user.id
        )
        response = user_client.get(self.URL)
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(folders)

    def test_folder_get_success(self, user_client):
        folder = factories.FolderFactory(created_by=user_client.user.id)
        response = user_client.get(self.URL + f"{folder.id}/")
        assert response.status_code == 200

    def test_folder_create_success(self, user_client):
        response = user_client.post(
            self.URL, json={"name": "Folder 1", "color": "blue"}
        )
        assert response.status_code == 200

    def test_folder_update_success(self, user_client):
        folder = factories.FolderFactory(created_by=user_client.user.id)
        response = user_client.patch(
            self.URL + f"{folder.id}/", json={"name": "New Name"}
        )
        assert response.status_code == 200

    def test_folder_delete_success(self, user_client):
        folder = factories.FolderFactory(created_by=user_client.user.id)
        response = user_client.delete(self.URL + f"{folder.id}/")
        assert response.status_code == 200

    def test_folders_delete_success(self, user_client):
        folders = factories.FolderFactory.create_batch(
            3, created_by=user_client.user.id
        )
        response = user_client.request(
            "DELETE", self.URL, json={"ids": [x.id for x in folders]}
        )
        assert response.status_code == 200
