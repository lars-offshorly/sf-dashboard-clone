import pytest
from tests import factories
from tests.utils import IntegrationTest


class TestDataset(IntegrationTest):
    URL = "/api/v1/datasets/"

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
    def dataset_create_data(self):
        return {
            "name": "Dataset 1",
            "color": "red",
            "colorType": "solid",
            "dataSource": "tickets",
            "module": "Tickets",
        }

    def test_dataset_list_success(self, user_client, widget_with_user):
        widget = widget_with_user(user_client.user)
        datasets = factories.DatasetFactory.create_batch(3, widget=widget)
        response = user_client.get(self.URL, params={"widgetId": widget.id})
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(datasets)

    def test_dataset_create_with_edit_session_success(
        self, user_client, widget_with_user, dataset_create_data
    ):
        widget = widget_with_user(user_client.user)
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard.id, editor_id=user_client.user.id
        )
        dataset_create_data["widgetId"] = widget.id
        response = user_client.post(self.URL, json=dataset_create_data)
        assert response.status_code == 200

    def test_dataset_create_widget_activity_created(
        self, user_client, widget_with_user, dataset_create_data
    ):
        widget = widget_with_user(user_client.user)
        dataset_create_data["widgetId"] = widget.id
        create_response = user_client.post(self.URL, json=dataset_create_data)

        widget_activity_response = user_client.get(
            f"/api/v1/widgets/{widget.id}/activities/"
        )
        assert widget_activity_response.status_code == 200
        assert len(widget_activity_response.json()["results"]) == 1

    def test_dataset_create_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, widget_with_user, dataset_create_data
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard.id, user_id=user_client.user.id
        )
        dataset_create_data["widgetId"] = widget.id
        response = user_client.post(self.URL, json=dataset_create_data)
        assert response.status_code == 400

    def test_dataset_create_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, widget_with_user, dataset_create_data
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard.id, user_id=user_client.user.id
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard_id, editor_id=user_client.user.id
        )
        dataset_create_data["widgetId"] = widget.id
        response = user_client.post(self.URL, json=dataset_create_data)
        assert response.status_code == 200

    def test_dataset_get_success(self, user_client, widget_with_user):
        widget = widget_with_user(user_client.user)
        dataset = factories.DatasetFactory(widget=widget)
        response = user_client.get(f"{self.URL}{dataset.id}")
        assert response.status_code == 200

    def test_dataset_update_with_edit_session_success(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard.id, editor_id=user_client.user.id
        )
        dataset = factories.DatasetFactory(widget=widget)
        response = user_client.patch(
            f"{self.URL}{dataset.id}", json={"name": "Dataset 2"}
        )
        assert response.status_code == 200

    def test_dataset_update_widget_activity_created(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        dataset = factories.DatasetFactory(widget=widget)
        update_response = user_client.patch(
            f"{self.URL}{dataset.id}", json={"name": "Dataset 2"}
        )

        widget_activity_response = user_client.get(
            f"/api/v1/widgets/{widget.id}/activities/"
        )
        assert widget_activity_response.status_code == 200
        assert len(widget_activity_response.json()["results"]) == 1

    def test_dataset_update_filter_widget_activity_created(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        dataset = factories.DatasetFactory(widget=widget)
        update_response = user_client.patch(
            f"{self.URL}{dataset.id}",
            json={
                "name": "Dataset 2",
                "filters": {"items": [{"type": "employmentStatus", "value": "Active"}]},
            },
        )

        widget_activity_response = user_client.get(
            f"/api/v1/widgets/{widget.id}/activities/"
        )
        assert widget_activity_response.status_code == 200
        assert (
            len(widget_activity_response.json()["results"]) == 2
        )  # dataset updated + filter added activities

    def test_dataset_update_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            user_id=user_client.user.id + 1, dashboard_id=widget.dashboard.id
        )
        dataset = factories.DatasetFactory(widget=widget)
        response = user_client.patch(
            f"{self.URL}{dataset.id}", json={"name": "Dataset 2"}
        )
        assert response.status_code == 400

    def test_dataset_update_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            user_id=user_client.user.id + 1, dashboard_id=widget.dashboard.id
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard.id, editor_id=user_client.user.id
        )
        dataset = factories.DatasetFactory(widget=widget)
        response = user_client.patch(
            f"{self.URL}{dataset.id}", json={"name": "Dataset 2"}
        )
        assert response.status_code == 200

    def test_dataset_delete_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard_id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=widget.dashboard.id, editor_id=user_client.user.id
        )
        dataset = factories.DatasetFactory(widget=widget)
        response = user_client.delete(f"{self.URL}{dataset.id}")
        assert response.status_code == 200

    def test_dataset_delete_widget_activity_created(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        dataset = factories.DatasetFactory(widget=widget)
        delete_response = user_client.delete(f"{self.URL}{dataset.id}")

        widget_activity_response = user_client.get(
            f"/api/v1/widgets/{widget.id}/activities/"
        )
        assert widget_activity_response.status_code == 200
        assert len(widget_activity_response.json()["results"]) == 1

    def test_dataset_delete_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=widget.dashboard_id, user_id=user_client.user.id + 1
        )
        dataset = factories.DatasetFactory(widget=widget)
        response = user_client.delete(f"{self.URL}{dataset.id}")
        assert response.status_code == 400

    def test_get_dataset_list_for_widget_template_success(self, user_client, widget_template_with_user):  # type: ignore
        widget_template = widget_template_with_user(user_client.user)
        datasets = factories.DatasetFactory.create_batch(
            3,
            widget_template_id=widget_template.id,
            widget=None,
            widget_id=None,
            created_by=user_client.user.id,
        )
        response = user_client.get(
            "/api/v1/widget-template/datasets/",
            params={"widgetTemplateId": widget_template.id},
        )
        assert response.status_code == 200, response.json()
        assert len(response.json()["results"]) == len(datasets)

    def test_dataset_create_for_widget_template_success(
        self, user_client, widget_template_with_user, dataset_create_data
    ):
        widget_template = widget_template_with_user(user_client.user)
        dataset_create_data["widgetTemplateId"] = widget_template.id
        response = user_client.post(
            "/api/v1/widget-template/datasets/", json=dataset_create_data
        )
        assert response.status_code == 200, response.json()

    def test_dataset_get_for_widget_template_success(
        self, user_client, widget_template_with_user
    ):
        widget_template = widget_template_with_user(user_client.user)
        dataset = factories.DatasetFactory(
            widget_template_id=widget_template.id,
            widget=None,
            widget_id=None,
            created_by=user_client.user.id,
        )
        response = user_client.get(f"/api/v1/widget-template/datasets/{dataset.id}/")
        assert response.status_code == 200, response.json()

    def test_dataset_update_for_widget_template_success(
        self, user_client, widget_template_with_user
    ):
        widget_template = widget_template_with_user(user_client.user)
        dataset = factories.DatasetFactory(
            widget_template_id=widget_template.id,
            widget=None,
            widget_id=None,
            created_by=user_client.user.id,
        )
        response = user_client.patch(
            f"/api/v1/widget-template/datasets/{dataset.id}/",
            json={"name": "Dataset 2"},
        )
        assert response.status_code == 200, response.json()
