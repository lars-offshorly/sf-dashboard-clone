import datetime

from tests import factories
from tests.utils import IntegrationTest


class TestEditSession(IntegrationTest):
    URL = "/api/v1/edit-sessions/"

    def test_edit_session_get_list_success(self, user_client):
        dashboards = factories.DashboardFactory.create_batch(size=3)
        dash_users = [
            factories.DashboardUserFactory(
                dashboard_id=x.id, user_id=user_client.user.id
            )
            for x in dashboards
        ]
        edit_sessions = [
            factories.EditSessionFactory(
                dashboard_id=x.id, updated_at=datetime.datetime.now()
            )
            for x in dashboards
        ]
        response = user_client.get(
            self.URL, params={"dashboardIdIn": ",".join(str(x.id) for x in dashboards)}
        )
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(edit_sessions)

    def test_edit_session_get_success(self, user_client):
        dashboard = factories.DashboardFactory()
        dash_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id
        )
        edit_session = factories.EditSessionFactory(
            id=dashboard.id,
            dashboard_id=dashboard.id,
            updated_at=datetime.datetime.now(),
        )
        response = user_client.get(f"{self.URL}{edit_session.id}")
        assert response.status_code == 200

    def test_edit_session_gets_created_when_not_exists_success(self, user_client):
        dashboard = factories.DashboardFactory()
        dash_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id
        )
        response = user_client.get(f"{self.URL}{dashboard.id}")
        assert response.status_code == 200

    def test_edit_session_update_success(self, user_client):
        dashboard = factories.DashboardFactory()
        dash_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id
        )
        edit_session = factories.EditSessionFactory(
            id=dashboard.id, dashboard_id=dashboard.id
        )
        response = user_client.put(
            f"{self.URL}{edit_session.id}", json={"editorId": None}
        )
        assert response.status_code == 200
