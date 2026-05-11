import pytest
from tests import factories
from tests.utils import IntegrationTest


class TestParameter(IntegrationTest):
    URL = "/api/v1/parameters/"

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
    def parameter_create_data(self):
        return {
            "name": "Parameter 1",
            "fields": ["field1", "field2", "field3"],
        }

    def test_parameter_list_success(self, user_client, widget_with_user):
        widget = widget_with_user(user_client.user)
        parameters = factories.ParameterFactory.create_batch(3, widget=widget)
        response = user_client.get(self.URL, params={"widgetId": widget.id})
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(parameters)

    def test_parameter_create_with_edit_session_success(
        self, user_client, widget_with_user, parameter_create_data
    ):
        widget = widget_with_user(user_client.user)
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard.id, editor_id=user_client.user.id
        )
        parameter_create_data["widgetId"] = widget.id
        response = user_client.post(self.URL, json=parameter_create_data)
        assert response.status_code == 200

    def test_parameter_create_widget_activity_created(
        self, user_client, widget_with_user, parameter_create_data
    ):
        widget = widget_with_user(user_client.user)
        parameter_create_data["widgetId"] = widget.id
        create_response = user_client.post(self.URL, json=parameter_create_data)

        widget_activity_response = user_client.get(
            f"/api/v1/widgets/{widget.id}/activities/"
        )
        assert widget_activity_response.status_code == 200
        assert len(widget_activity_response.json()["results"]) == 1

    def test_parameter_create_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, widget_with_user, parameter_create_data
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard.id, user_id=user_client.user.id + 1
        )
        parameter_create_data["widgetId"] = widget.id
        response = user_client.post(self.URL, json=parameter_create_data)
        assert response.status_code == 400

    def test_parameter_create_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, widget_with_user, parameter_create_data
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard.id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard_id, editor_id=user_client.user.id
        )
        parameter_create_data["widgetId"] = widget.id
        response = user_client.post(self.URL, json=parameter_create_data)
        assert response.status_code == 200

    def test_parameter_get_success(self, user_client, widget_with_user):
        widget = widget_with_user(user_client.user)
        parameter = factories.ParameterFactory(widget=widget)
        response = user_client.get(f"{self.URL}{parameter.id}")
        assert response.status_code == 200

    def test_parameter_update_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard.id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard.id, editor_id=user_client.user.id
        )
        parameter = factories.ParameterFactory(widget=widget)
        response = user_client.patch(
            f"{self.URL}{parameter.id}", json={"name": "Parameter 2"}
        )
        assert response.status_code == 200

    def test_parameter_update_widget_activity_created(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        parameter = factories.ParameterFactory(widget=widget)
        update_response = user_client.patch(
            f"{self.URL}{parameter.id}", json={"name": "Parameter 2"}
        )

        widget_activity_response = user_client.get(
            f"/api/v1/widgets/{widget.id}/activities/"
        )
        assert widget_activity_response.status_code == 200
        assert len(widget_activity_response.json()["results"]) == 1

    def test_parameter_update_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard.id, user_id=user_client.user.id + 1
        )
        parameter = factories.ParameterFactory(widget=widget)
        response = user_client.patch(
            f"{self.URL}{parameter.id}", json={"name": "Parameter 2"}
        )
        assert response.status_code == 400

    def test_parameter_delete_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard.id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard.id, editor_id=user_client.user.id
        )
        parameter = factories.ParameterFactory(widget=widget)
        response = user_client.delete(f"{self.URL}{parameter.id}")
        assert response.status_code == 200

    def test_parameter_delete_widget_activity_created(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        parameter = factories.ParameterFactory(widget=widget)
        delete_response = user_client.delete(f"{self.URL}{parameter.id}")

        widget_activity_response = user_client.get(
            f"/api/v1/widgets/{widget.id}/activities/"
        )
        assert widget_activity_response.status_code == 200
        assert (
            len(widget_activity_response.json()["results"]) == 1
        ), widget_activity_response.json()

    def test_parameter_delete_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard.id, user_id=user_client.user.id + 1
        )
        parameter = factories.ParameterFactory(widget=widget)
        response = user_client.delete(f"{self.URL}{parameter.id}")
        assert response.status_code == 400

    def test_get_parameter_list_for_widget_template_success(self, user_client, widget_template_with_user):  # type: ignore
        widget_template = widget_template_with_user(user_client.user)
        parameters = factories.ParameterFactory.create_batch(
            3,
            widget_template_id=widget_template.id,
            widget=None,
            widget_id=None,
            created_by=user_client.user.id,
        )
        response = user_client.get(
            "/api/v1/widget-template/parameters/",
            params={"widgetTemplateId": widget_template.id},
        )
        assert response.status_code == 200, response.json()
        assert len(response.json()["results"]) == len(parameters)

    def test_parameter_create_for_widget_template_success(
        self, user_client, widget_template_with_user, parameter_create_data
    ):
        widget_template = widget_template_with_user(user_client.user)
        parameter_create_data["widgetTemplateId"] = widget_template.id
        response = user_client.post(
            "/api/v1/widget-template/parameters/", json=parameter_create_data
        )
        assert response.status_code == 200, response.json()

    def test_parameter_get_for_widget_template_success(
        self, user_client, widget_template_with_user
    ):
        widget_template = widget_template_with_user(user_client.user)
        parameter = factories.ParameterFactory(
            widget_template_id=widget_template.id,
            widget=None,
            widget_id=None,
            created_by=user_client.user.id,
        )
        response = user_client.get(
            f"/api/v1/widget-template/parameters/{parameter.id}/"
        )
        assert response.status_code == 200, response.json()

    def test_parameter_update_for_widget_template_success(
        self, user_client, widget_template_with_user
    ):
        widget_template = widget_template_with_user(user_client.user)
        parameter = factories.ParameterFactory(
            widget_template_id=widget_template.id,
            widget=None,
            widget_id=None,
            created_by=user_client.user.id,
        )
        response = user_client.patch(
            f"/api/v1/widget-template/parameters/{parameter.id}/",
            json={"name": "Parameter 2"},
        )
        assert response.status_code == 200, response.json()
