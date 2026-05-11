import pytest

from core.models import DashboardTemplate
from tests import factories
from tests.utils import IntegrationTest


class TestDashboardTemplate(IntegrationTest):
    URL = "api/v1/dashboard_templates/"

    @pytest.fixture
    def migrate(self, db_session):
        from core.commands.templates import migrate

        return migrate(session=db_session)

    @pytest.fixture
    def run_background_tasks_in_the_same_thread(self, monkeypatch):
        def fake_add_task(_, function, *args, **kwargs):
            return function(*args, **kwargs)

        monkeypatch.setattr(
            "v1.endpoints.dashboard_template.BackgroundTasks.add_task", fake_add_task
        )

    def test_dashboard_template_use_success(
        self, user_client, migrate, db_session, run_background_tasks_in_the_same_thread
    ):
        default_dashboard_templates = (
            db_session.query(DashboardTemplate).where(True).all()
        )
        assert default_dashboard_templates
        for dashboard_template in default_dashboard_templates:
            response = user_client.post(
                f"{self.URL}{dashboard_template.id}/use/", json={"module": "Dashboards"}
            )
            assert response.status_code == 200


class TestBulkDeleteDashboardTemplates(IntegrationTest):
    URL = "api/v1/dashboard_templates/bulk_delete/"

    def test_bulk_delete_dashboard_templates_success(self, organization_admin_client):
        templates = factories.DashboardTemplateFactory.create_batch(
            3, created_by=organization_admin_client.user.id
        )
        response = organization_admin_client.request(
            "DELETE", self.URL, json={"ids": [t.id for t in templates]}
        )
        assert response.status_code == 200

    def test_bulk_delete_dashboard_templates_forbidden(self, user_client):
        templates = factories.DashboardTemplateFactory.create_batch(
            2, created_by=user_client.user.id
        )
        response = user_client.request(
            "DELETE", self.URL, json={"ids": [t.id for t in templates]}
        )
        assert response.status_code == 400


class TestBulkUpdateDashboardTemplates(IntegrationTest):
    URL = "api/v1/dashboard_templates/bulk_update/"

    def test_bulk_update_dashboard_templates_success(self, organization_admin_client):
        templates = factories.DashboardTemplateFactory.create_batch(
            2, created_by=organization_admin_client.user.id
        )
        payload = [{"id": t.id, "name": f"Updated {t.id}"} for t in templates]
        response = organization_admin_client.patch(self.URL, json=payload)
        assert response.status_code == 200

    def test_bulk_update_dashboard_templates_forbidden(self, user_client):
        templates = factories.DashboardTemplateFactory.create_batch(
            2, created_by=user_client.user.id
        )
        payload = [{"id": t.id, "name": f"Updated {t.id}"} for t in templates]
        response = user_client.patch(self.URL, json=payload)
        assert response.status_code == 400
