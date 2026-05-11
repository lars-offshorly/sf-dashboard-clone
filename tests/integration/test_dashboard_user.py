from tests import factories
from tests.utils import IntegrationTest


class TestDashboardUser(IntegrationTest):
    URL = "/api/v1/dashboard_users/"

    def test_dashboard_user_list_success(self, user_client):
        dashboard = factories.DashboardFactory()
        dashboard_users = factories.DashboardUserFactory.create_batch(
            3, dashboard_id=dashboard.id
        )
        response = user_client.get(self.URL)
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(dashboard_users)
