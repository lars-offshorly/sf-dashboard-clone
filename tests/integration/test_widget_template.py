from tests import factories
from tests.utils import IntegrationTest


class TestBulkDeleteWidgetTemplates(IntegrationTest):
    URL = "/api/v1/widget-templates/bulk-delete/"

    def test_bulk_delete_widget_templates_success(self, organization_admin_client):
        templates = factories.WidgetTemplateFactory.create_batch(
            3, created_by=organization_admin_client.user.id
        )
        response = organization_admin_client.request(
            "DELETE", self.URL, json={"ids": [t.id for t in templates]}
        )
        assert response.status_code == 200

    def test_bulk_delete_widget_templates_forbidden(self, user_client):
        templates = factories.WidgetTemplateFactory.create_batch(
            2, created_by=user_client.user.id
        )
        response = user_client.request(
            "DELETE", self.URL, json={"ids": [t.id for t in templates]}
        )
        assert response.status_code == 400


class TestBulkUpdateWidgetTemplates(IntegrationTest):
    URL = "/api/v1/widget-templates/"

    def test_bulk_update_widget_templates_success(self, organization_admin_client):
        templates = factories.WidgetTemplateFactory.create_batch(
            2, created_by=organization_admin_client.user.id
        )
        payload = [{"id": t.id, "name": f"Updated {t.id}"} for t in templates]
        response = organization_admin_client.patch(self.URL, json=payload)
        assert response.status_code == 200

    def test_bulk_update_widget_templates_forbidden(self, user_client):
        templates = factories.WidgetTemplateFactory.create_batch(
            2, created_by=user_client.user.id
        )
        payload = [{"id": t.id, "name": f"Updated {t.id}"} for t in templates]
        response = user_client.patch(self.URL, json=payload)
        assert response.status_code == 400
