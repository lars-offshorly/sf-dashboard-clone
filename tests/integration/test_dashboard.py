import pytest

from core.dto.common.user import User
from core.models.dashboard_activity import DashboardActivityTypes
from core.models.dashboard_user import SharedDashboardRoles
from tests import factories
from tests.utils import IntegrationTest


class TestDashboard(IntegrationTest):
    URL = "api/v1/dashboards/"

    @pytest.fixture
    def dashboard_create_data(self):
        return {"name": "Dashboard 1", "color": "red"}

    @pytest.fixture()
    def dashboard_with_user(self):
        def inner(user):
            dashboard = factories.DashboardFactory(created_by=user.id)
            dashboard_user = factories.DashboardUserFactory(
                user_id=user.id, dashboard_id=dashboard.id
            )
            return dashboard

        return inner

    def test_dashboard_list_success(self, user_client, dashboard_with_user):
        dashboards = [dashboard_with_user(user_client.user) for _ in range(3)]
        response = user_client.get(self.URL)
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(dashboards)

    def test_dashboard_get_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        response = user_client.get(self.URL + f"{dashboard.id}/")
        assert response.status_code == 200

    def test_dashboard_create_success(self, user_client, dashboard_create_data):
        response = user_client.post(self.URL, json=dashboard_create_data)
        assert response.status_code == 200

    def test_dashboard_create_with_same_name_fail(
        self, user_client, dashboard_create_data
    ):
        response = user_client.post(self.URL, json=dashboard_create_data)
        assert response.status_code == 200
        response_1 = user_client.post(self.URL, json=dashboard_create_data)
        assert response_1.status_code == 400

    def test_dashboard_update_without_edit_session_when_dashboard_is_not_shared_success(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        response = user_client.patch(
            self.URL + f"{dashboard.id}/", json={"name": "Dashboard 2"}
        )
        assert response.status_code == 200

    def test_dashboard_update_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id + 1
        )
        response = user_client.patch(
            self.URL + f"{dashboard.id}/", json={"name": "Dashboard 2"}
        )
        assert response.status_code == 400

    def test_dashboard_update_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=dashboard.id, editor_id=user_client.user.id
        )
        response = user_client.patch(
            self.URL + f"{dashboard.id}/", json={"name": "Dashboard 2"}
        )
        assert response.status_code == 200

    def test_dashboard_update_with_edit_session_success(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=dashboard.id, editor_id=user_client.user.id
        )
        response = user_client.patch(
            self.URL + f"{dashboard.id}/", json={"name": "Dashboard 2"}
        )
        assert response.status_code == 200

    def test_dashboard_delete_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        response = user_client.delete(self.URL + f"{dashboard.id}/")
        assert response.status_code == 200

    def test_share_dashboard_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        response = user_client.post(
            self.URL + f"{dashboard.id}/share/",
            json={"sharedTo": [{"userId": 2, "role": "member"}]},
        )
        assert response.status_code == 200

    def test_update_name_dashboard_activity_created(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        update_response = user_client.patch(
            f"{self.URL}{dashboard.id}/",
            json={"name": "Dashboard 2"},
        )
        activities_response = user_client.get(f"{self.URL}{dashboard.id}/activities/")
        assert activities_response.status_code == 200
        assert len(activities_response.json()["results"]) == 1

    def test_share_dashboard_activity_created(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        share_response = user_client.post(
            f"{self.URL}{dashboard.id}/share/",
            json={"sharedTo": [{"userId": 2, "role": "member"}]},
        )
        activities_response = user_client.get(f"{self.URL}{dashboard.id}/activities/")
        assert activities_response.status_code == 200
        assert len(activities_response.json()["results"]) == 1

    def test_copy_dashboard_success(self, user_client, dashboard_with_user, auth):
        dashboard = dashboard_with_user(user_client.user)
        share_response = user_client.post(
            self.URL + f"{dashboard.id}/share/",
            json={"sharedTo": [{"userId": 2, "role": "member"}]},
        )
        assert share_response.status_code == 200

        auth(
            User(
                id=2,
                is_email_confirmed=True,
                is_authenticated=True,
                role_permissions={},
                token="",
                role="Admin",
                organization_id=1,
            )
        )
        copy_response = user_client.post(
            self.URL + f"{dashboard.id}/copy/",
        )
        assert copy_response.status_code == 200

    def test_duplicate_dashboard_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        response = user_client.post(self.URL + f"{dashboard.id}/duplicate/")
        assert response.status_code == 200

    def test_stop_sharing_dashboard_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        response = user_client.patch(
            self.URL + f"{dashboard.id}/stop-sharing/",
        )
        assert response.status_code == 200

    def test_stop_sharing_dashboard_activity_created(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id,
            user_id=user_client.user.id + 1,
            role=SharedDashboardRoles.MEMBER,
        )
        response = user_client.patch(
            f"{self.URL}{dashboard.id}/stop-sharing/",
        )
        activities_response = user_client.get(f"{self.URL}{dashboard.id}/activities/")
        assert activities_response.status_code == 200
        assert len(activities_response.json()["results"]) == 1

    def test_dashboard_user_list_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        response = user_client.get(self.URL + f"{dashboard.id}/users")
        assert response.status_code == 200
        assert len(response.json()["results"]) == 1

    def test_dashboard_activity_list_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        activities = factories.DashboardActivityFactory.create_batch(
            3,
            dashboard_id=dashboard.id,
            activity_type=DashboardActivityTypes.dashboard_name_was_changed,
        )
        response = user_client.get(f"{self.URL}{dashboard.id}/activities/")
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(activities)

    def test_dashboard_activity_list_search_by_widget_name(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        _ = factories.DashboardActivityFactory.create_batch(
            3,
            dashboard_id=dashboard.id,
            activity_type=DashboardActivityTypes.dashboard_name_was_changed,
        )
        activity_with_widget_name = factories.DashboardActivityFactory(
            dashboard_id=dashboard.id,
            activity_type=DashboardActivityTypes.widget_added,
            details={"widgetName": "Widget to Search"},
        )
        response = user_client.get(
            f"{self.URL}{dashboard.id}/activities/",
            params={"widgetName": "Widget to Search"},
        )
        assert response.status_code == 200
        assert len(response.json()["results"]) == 1
        assert response.json()["results"][0]["id"] == activity_with_widget_name.id

    def test_change_dashboard_user_role_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        share_response = user_client.post(
            self.URL + f"{dashboard.id}/share/",
            json={"sharedTo": [{"userId": 2, "role": "member"}]},
        )
        assert share_response.status_code == 200

        change_role_response = user_client.patch(
            self.URL + f"{dashboard.id}/change-user-role/",
            json={"userId": 2, "role": "viewer"},
        )
        assert change_role_response.status_code == 200

    def test_delete_dashboard_users_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        dashboard_users = factories.DashboardUserFactory.create_batch(
            3, dashboard_id=dashboard.id
        )
        response = user_client.request(
            "DELETE",
            self.URL + f"{dashboard.id}/users/",
            json={"ids": [x.user_id for x in dashboard_users]},
        )
        assert response.status_code == 200, response.json()

    def test_make_dashboard_template_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        category = factories.CategoryFactory()
        response = user_client.post(
            self.URL + f"{dashboard.id}/make-template/",
            json={"categoryId": category.id},
        )
        assert response.status_code == 200, response.json()

    def test_change_position_dashboard_success(self, user_client, dashboard_with_user):
        target_dashboard = factories.DashboardFactory(created_by=user_client.user.id)
        target_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=target_dashboard.id, user_id=user_client.user.id
        )
        dashboard = dashboard_with_user(user_client.user)
        response = user_client.patch(
            self.URL + f"{dashboard.id}/change-position/",
            json={"module": "Dashboards", "targetDashboardId": target_dashboard.id},
        )
        assert response.status_code == 200, response.json()

    def test_bind_integration_credentials_success(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        credentials = factories.IntegrationCredentialsFactory(
            created_by=user_client.user.id
        )
        response = user_client.patch(
            f"{self.URL}{dashboard.id}/bind-integration-credentials/",
            json={"integrationCredentialsId": credentials.id},
        )
        assert response.status_code == 200
