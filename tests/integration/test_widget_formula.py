import pytest

from core.common.enum import WidgetFormulaTypes
from tests import factories
from tests.utils import IntegrationTest


class TestFormula(IntegrationTest):
    URL = "/api/v1/formula/"

    @pytest.fixture()
    def widget_with_user(self):
        def inner(user):
            dashboard = factories.DashboardFactory(created_by=user.id)
            dashboard_user = factories.DashboardUserFactory(
                user_id=user.id, dashboard_id=dashboard.id
            )
            widget = factories.WidgetFactory(created_by=user.id, dashboard=dashboard)
            return widget

        return inner

    @pytest.fixture()
    def widget_template_with_user(self):
        def inner(user):
            dashboard_template = factories.DashboardTemplateFactory(created_by=user.id)
            widget_template = factories.WidgetTemplateFactory(
                created_by=user.id, dashboard_template=dashboard_template
            )
            return widget_template

        return inner

    @pytest.fixture()
    def formula_create_data(self):
        return {
            "name": "Formula 1",
            "type": WidgetFormulaTypes.OPERATOR.value,
            "value": "",
        }

    @pytest.fixture()
    def set_formula_data(self, formula_create_data):
        return {
            "formula": [formula_create_data, formula_create_data, formula_create_data],
        }

    def test_formula_list_success(self, user_client, widget_with_user):
        widget = widget_with_user(user_client.user)
        formulas = factories.FormulaFactory.create_batch(3, widget=widget)
        response = user_client.get(self.URL, params={"widgetId": widget.id})
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(formulas)

    def test_formula_create_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, widget_with_user, formula_create_data
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard_id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard.id, editor_id=user_client.user.id
        )
        formula_create_data["widgetId"] = widget.id
        response = user_client.post(self.URL, json=formula_create_data)
        assert response.status_code == 200, response.json()

    def test_formula_create_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, widget_with_user, formula_create_data
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard_id, user_id=user_client.user.id + 1
        )
        formula_create_data["widgetId"] = widget.id
        response = user_client.post(self.URL, json=formula_create_data)
        assert response.status_code == 400, response.json()

    def test_formula_set_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, widget_with_user, set_formula_data
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard_id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard.id, editor_id=user_client.user.id
        )
        set_formula_data["widgetId"] = widget.id
        response = user_client.post("/api/v1/set-formula/", json=set_formula_data)
        assert response.status_code == 200, response.json()

    def test_formula_set_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, widget_with_user, set_formula_data
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard_id, user_id=user_client.user.id + 1
        )
        set_formula_data["widgetId"] = widget.id
        response = user_client.post("/api/v1/set-formula/", json=set_formula_data)
        assert response.status_code == 400

    def test_formula_get_success(self, user_client, widget_with_user):
        widget = widget_with_user(user_client.user)
        formula = factories.FormulaFactory(widget=widget)
        response = user_client.get(f"{self.URL}{formula.id}")
        assert response.status_code == 200

    def test_formula_update_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard_id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard.id, editor_id=user_client.user.id
        )
        formula = factories.FormulaFactory(widget=widget)
        response = user_client.patch(
            f"{self.URL}{formula.id}", json={"name": "Formula 2"}
        )
        assert response.status_code == 200

    def test_formula_update_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard_id, user_id=user_client.user.id + 1
        )
        formula = factories.FormulaFactory(widget=widget)
        response = user_client.patch(
            f"{self.URL}{formula.id}", json={"name": "Formula 2"}
        )
        assert response.status_code == 400

    def test_formula_delete_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard.id, editor_id=user_client.user.id
        )
        formula = factories.FormulaFactory(widget=widget)
        response = user_client.delete(f"{self.URL}{formula.id}")
        assert response.status_code == 200

    def test_formula_delete_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.id, user_id=user_client.user.id + 1
        )
        formula = factories.FormulaFactory(widget=widget)
        response = user_client.delete(f"{self.URL}{formula.id}")
        assert response.status_code == 400

    def test_get_formula_list_for_widget_template_success(self, user_client, widget_template_with_user):  # type: ignore
        widget_template = widget_template_with_user(user_client.user)
        formulas = factories.FormulaFactory.create_batch(
            3,
            widget_template_id=widget_template.id,
            widget=None,
            widget_id=None,
            created_by=user_client.user.id,
        )
        response = user_client.get(
            "/api/v1/widget-template/formula/",
            params={"widgetTemplateId": widget_template.id},
        )
        assert response.status_code == 200, response.json()
        assert len(response.json()["results"]) == len(formulas)

    def test_formula_create_for_widget_template_success(
        self, user_client, widget_template_with_user, formula_create_data
    ):
        widget_template = widget_template_with_user(user_client.user)
        formula_create_data["widgetTemplateId"] = widget_template.id
        response = user_client.post(
            "/api/v1/widget-template/formula/", json=formula_create_data
        )
        assert response.status_code == 200, response.json()

    def test_formula_get_for_widget_template_success(
        self, user_client, widget_template_with_user
    ):
        widget_template = widget_template_with_user(user_client.user)
        formula = factories.FormulaFactory(
            widget_template_id=widget_template.id,
            widget=None,
            widget_id=None,
            created_by=user_client.user.id,
        )
        response = user_client.get(f"/api/v1/widget-template/formula/{formula.id}/")
        assert response.status_code == 200, response.json()

    def test_formula_update_for_widget_template_success(
        self, user_client, widget_template_with_user
    ):
        widget_template = widget_template_with_user(user_client.user)
        formula = factories.FormulaFactory(
            widget_template_id=widget_template.id,
            widget=None,
            widget_id=None,
            created_by=user_client.user.id,
        )
        response = user_client.patch(
            f"/api/v1/widget-template/formula/{formula.id}/",
            json={"name": "Formula 2"},
        )
        assert response.status_code == 200, response.json()

    def test_formula_set_for_widget_template_success(
        self, user_client, widget_template_with_user, set_formula_data
    ):
        widget_template = widget_template_with_user(user_client.user)
        set_formula_data["widgetTemplateId"] = widget_template.id
        response = user_client.post(
            "/api/v1/widget-template/set-formula/", json=set_formula_data
        )
        assert response.status_code == 200, response.json()
