import datetime
import json

import pytest

from core.common.enum import WidgetTypeIds
from core.dto.common.user import User
from core.models import WidgetActivity, WidgetSettings
from core.models.widget_activity import WidgetActivityTypes
from tests import factories
from tests.utils import IntegrationTest


class TestWidget(IntegrationTest):
    URL = "/api/v1/widgets/"

    @pytest.fixture()
    def dashboard_with_user(self):
        def inner(user):
            dashboard = factories.DashboardFactory(created_by=user.id)
            dashboard_user = factories.DashboardUserFactory(
                user_id=user.id, dashboard_id=dashboard.id
            )
            return dashboard

        return inner

    @pytest.fixture
    def widget_create_data(self):
        return {
            "name": "Widget 1",
            "order": 1,
            "type_id": WidgetTypeIds.CHART,
            "dashboard_id": 1,
        }

    def test_widget_list_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        widgets = factories.WidgetFactory.create_batch(
            3, dashboard=dashboard, created_by=user_client.user.id
        )
        response = user_client.get(self.URL, params={"dashboardId": dashboard.id})
        assert response.status_code == 200, response.json()
        assert len(response.json()["results"]) == len(widgets)

    def test_widget_get_success(self, user_client):
        widget = factories.WidgetFactory(created_by=user_client.user.id)
        response = user_client.get(f"{self.URL}{widget.id}")
        assert response.status_code == 200

    def test_widget_create_dashboard_and_widget_activities_created(
        self, user_client, dashboard_with_user, widget_create_data
    ):
        dashboard = dashboard_with_user(user_client.user)
        widget_type = factories.WidgetTypeFactory()
        widget_create_data |= {"dashboard_id": dashboard.id, "type_id": widget_type.id}
        widget_create_response = user_client.post(self.URL, json=widget_create_data)
        assert widget_create_response.status_code == 200

        dashboard_activity_response = user_client.get(
            f"/api/v1/dashboards/{dashboard.id}/activities/"
        )
        assert len(dashboard_activity_response.json()["results"]) == 1

        widget_activity_response = user_client.get(
            f"/api/v1/widgets/{widget_create_response.json()['id']}/activities/"
        )
        assert len(widget_activity_response.json()["results"]) == 1

    def test_widget_create_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, dashboard_with_user, widget_create_data
    ):
        dashboard = dashboard_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id + 1
        )
        widget_type = factories.WidgetTypeFactory()
        widget_create_data |= {"dashboard_id": dashboard.id, "type_id": widget_type.id}
        response = user_client.post(self.URL, json=widget_create_data)
        assert response.status_code == 400

    def test_widget_settings_update_chart_type_edited_widget_activity_created(
        self, user_client, dashboard_with_user, widget_create_data, db_session
    ):
        dashboard = dashboard_with_user(user_client.user)
        widget_create_data |= {
            "dashboard_id": dashboard.id,
            "type_id": factories.WidgetTypeFactory(id=WidgetTypeIds.CHART).id,
        }
        response = user_client.post(self.URL, json=widget_create_data)
        widget_id = response.json()["id"]
        assert response.status_code == 200

        change_settings_response = user_client.patch(
            f"{self.URL}{widget_id}/settings/", json={"chart_type": "line"}
        )
        assert change_settings_response.status_code == 200

        assert (
            db_session.query(WidgetActivity)
            .where(
                WidgetActivity.widget_id == widget_id,
                WidgetActivity.activity_type == WidgetActivityTypes.chart_type_edited,
            )
            .count()
            == 1
        )

    def test_widget_settings_update_when_widget_and_settings_have_different_ids_success(
        self, user_client, dashboard_with_user, widget_create_data, db_session
    ):
        dashboard = dashboard_with_user(user_client.user)
        widget_create_data |= {
            "dashboard_id": dashboard.id,
            "type_id": factories.WidgetTypeFactory(id=WidgetTypeIds.CHART).id,
        }
        response = user_client.post(self.URL, json=widget_create_data)
        widget_id = response.json()["id"]
        db_session.query(WidgetSettings).filter(
            WidgetSettings.widget_id == widget_id
        ).update({"id": 99})
        db_session.commit()
        change_settings_response = user_client.patch(
            f"{self.URL}{widget_id}/settings/", json={"chart_type": "line"}
        )
        assert change_settings_response.status_code == 200
        assert (
            db_session.query(WidgetSettings)
            .filter(
                WidgetSettings.widget_id == widget_id,
                WidgetSettings.chart_type == "line",
            )
            .count()
            == 1
        )

    def test_widget_create_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, dashboard_with_user, widget_create_data
    ):
        dashboard = dashboard_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=dashboard.id, editor_id=user_client.user.id
        )
        widget_type = factories.WidgetTypeFactory()
        widget_create_data |= {"dashboard_id": dashboard.id, "type_id": widget_type.id}
        response = user_client.post(self.URL, json=widget_create_data)
        assert response.status_code == 200

    def test_widget_update_without_edit_session_fail(
        self, user_client, dashboard_with_user
    ):
        widget = factories.WidgetFactory(created_by=user_client.user.id)
        response = user_client.patch(
            f"{self.URL}{widget.id}", json={"name": "Widget 2"}
        )
        assert response.status_code == 400

    def test_widget_update_with_edit_session_success(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        widget = factories.WidgetFactory(
            created_by=user_client.user.id, dashboard=dashboard
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=dashboard.id, editor_id=user_client.user.id
        )
        response = user_client.patch(
            f"{self.URL}{widget.id}", json={"name": "Widget 2"}
        )
        assert response.status_code == 200

    def test_widget_update_widget_activity_created(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        widget = factories.WidgetFactory(
            created_by=user_client.user.id, dashboard=dashboard
        )
        update_response = user_client.patch(
            f"{self.URL}{widget.id}", json={"name": "Widget 2"}
        )

        widget_activity_response = user_client.get(f"{self.URL}{widget.id}/activities/")
        assert widget_activity_response.status_code == 200
        assert len(widget_activity_response.json()["results"]) == 1

    def test_delete_widget_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id + 1
        )
        widget = factories.WidgetFactory(
            created_by=user_client.user.id, dashboard=dashboard
        )
        response = user_client.delete(f"{self.URL}{widget.id}")
        assert response.status_code == 400

    def test_delete_widget_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=dashboard.id, editor_id=user_client.user.id
        )
        widget = factories.WidgetFactory(
            created_by=user_client.user.id, dashboard=dashboard
        )
        response = user_client.delete(f"{self.URL}{widget.id}")
        assert response.status_code == 200

    def test_delete_widget_dashboard_activity_created(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        widget = factories.WidgetFactory(
            created_by=user_client.user.id, dashboard=dashboard
        )
        delete_response = user_client.delete(f"{self.URL}{widget.id}")
        assert delete_response.status_code == 200

        dashboard_activity_response = user_client.get(
            f"/api/v1/dashboards/{dashboard.id}/activities/"
        )
        assert len(dashboard_activity_response.json()["results"]) == 1

    def test_change_settings_widget_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id + 1
        )
        widget = factories.WidgetFactory(
            created_by=user_client.user.id, dashboard=dashboard
        )
        response = user_client.patch(
            f"{self.URL}{widget.id}/settings/", json={"height": 3}
        )
        assert response.status_code == 400

    def test_change_settings_widget_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id + 1
        )
        edit_session = factories.EditSessionFactory(
            dashboard_id=dashboard.id, editor_id=user_client.user.id
        )
        widget = factories.WidgetFactory(
            created_by=user_client.user.id, dashboard=dashboard
        )
        response = user_client.patch(
            f"{self.URL}{widget.id}/settings/", json={"height": 3}
        )
        assert response.status_code == 200

    def test_change_settings_widget_dashboard_activity_created(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        widget = factories.WidgetFactory(
            created_by=user_client.user.id, dashboard=dashboard
        )
        settings = factories.WidgetSettingsFactory(widget_id=widget.id)
        change_settings_response = user_client.patch(
            f"{self.URL}{widget.id}/settings/", json={"height": 3}
        )
        assert change_settings_response.status_code == 200

        dashboard_activity_response = user_client.get(
            f"/api/v1/dashboards/{dashboard.id}/activities/"
        )
        assert dashboard_activity_response.status_code == 200
        assert len(dashboard_activity_response.json()["results"]) == 1

    def test_widget_insights_list_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        widget = factories.WidgetFactory(
            created_by=user_client.user.id, dashboard=dashboard
        )
        insights = factories.WidgetInsightFactory.create_batch(3, widget_id=widget.id)
        response = user_client.get(f"{self.URL}{widget.id}/insights/")
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(insights)

    def test_widgets_layouts_list_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        widgets = factories.WidgetFactory.create_batch(
            5, created_by=user_client.user.id, dashboard=dashboard
        )
        for widget in widgets:
            factories.WidgetSettingsFactory(widget_id=widget.id)

        response = user_client.get(
            f"{self.URL}layouts/", params={"dashboardId": dashboard.id}
        )
        assert response.status_code == 200
        assert len(response.json()) == len(widgets)

    def test_get_leaderboard_widgets_owner_success(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        leaderboard_widget_type = factories.WidgetTypeFactory(
            id=WidgetTypeIds.LEADERBOARD.value
        )
        _ = factories.WidgetFactory.create_batch(
            3, dashboard=dashboard, created_by=user_client.user.id
        )
        leaderboard_widgets = factories.WidgetFactory.create_batch(
            size=2,
            dashboard=dashboard,
            type_=leaderboard_widget_type,
            created_by=user_client.user.id,
            is_leaderboard_root=True,
        )
        widget_settings = [
            factories.WidgetSettingsFactory(widget_id=x.id) for x in leaderboard_widgets
        ]  # widget settings are necessary to list leaderboards
        response = user_client.get("/api/v1/leaderboard-widgets/")
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(leaderboard_widgets)

    def test_get_leaderboard_widgets_participant_success(
        self, user_client, dashboard_with_user, auth
    ):
        dashboard = dashboard_with_user(user_client.user)
        leaderboard_widget_type = factories.WidgetTypeFactory(
            id=WidgetTypeIds.LEADERBOARD.value
        )
        _ = factories.WidgetFactory.create_batch(
            3, dashboard=dashboard, created_by=user_client.user.id
        )
        leaderboard_widgets = factories.WidgetFactory.create_batch(
            size=2,
            dashboard=dashboard,
            type_=leaderboard_widget_type,
            created_by=user_client.user.id,
            is_leaderboard_root=True,
        )
        widget_settings = [
            factories.WidgetSettingsFactory(widget_id=x.id, participants=[2, 3])
            for x in leaderboard_widgets
        ]
        auth(
            User(
                id=2,
                is_authenticated=True,
                is_email_verified=True,
                role_permissions={},
                role="Employee",
                token="",
                organization_id=1,
            )
        )
        response = user_client.get("/api/v1/leaderboard-widgets/")
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(leaderboard_widgets)

    def test_create_widget_insight_without_edit_session_when_dashboard_is_shared_fail(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id + 1
        )
        widget = factories.WidgetFactory(
            dashboard=dashboard, created_by=user_client.user.id
        )
        response = user_client.post(
            f"{self.URL}{widget.id}/insights/", json={"data": "Insight Data"}
        )
        assert response.status_code == 400

    def test_create_widget_insight_with_edit_session_when_dashboard_is_shared_success(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        other_dashboard_user = factories.DashboardUserFactory(
            dashboard_id=dashboard.id, user_id=user_client.user.id + 1
        )
        widget = factories.WidgetFactory(
            dashboard=dashboard, created_by=user_client.user.id
        )
        response = user_client.post(
            f"{self.URL}{widget.id}/insights/", json={"data": "Insight Data"}
        )
        assert response.status_code == 400

    def test_duplicate_widget_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        widget = factories.WidgetFactory(
            dashboard=dashboard, created_by=user_client.user.id
        )
        response = user_client.post(
            f"{self.URL}{widget.id}/duplicate/", json={"xAxis": 1, "yAxis": 1}
        )
        assert response.status_code == 200

    def test_duplicate_widget_dashboard_activity_created(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        widget = factories.WidgetFactory(
            dashboard=dashboard, created_by=user_client.user.id
        )
        duplicate_response = user_client.post(
            f"{self.URL}{widget.id}/duplicate/", json={"xAxis": 1, "yAxis": 1}
        )

        dashboard_activity_response = user_client.get(
            f"/api/v1/dashboards/{dashboard.id}/activities/"
        )
        assert dashboard_activity_response.status_code == 200
        assert len(dashboard_activity_response.json()["results"]) == 1

    def test_duplicate_leaderboard_widget_success(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        leaderboard_widget = factories.WidgetFactory(
            dashboard=dashboard,
            created_by=user_client.user.id,
            is_leaderboard_root=True,
        )
        widget_settings = factories.WidgetSettingsFactory(
            widget_id=leaderboard_widget.id
        )
        widget_to = factories.WidgetFactory(
            dashboard=dashboard, created_by=user_client.user.id
        )
        widget_to_settings = factories.WidgetSettingsFactory(widget_id=widget_to.id)
        response = user_client.post(
            f"{self.URL}{leaderboard_widget.id}/duplicate-leaderboard-widget/",
            json={"widgetId": widget_to.id},
        )
        assert response.status_code == 200

    def test_leaderboard_widget_bonus_points_list_success(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        leaderboard_widget = factories.WidgetFactory(
            dashboard=dashboard,
            created_by=user_client.user.id,
            is_leaderboard_root=True,
        )
        trigger = factories.BonusTriggerFactory(widget_id=leaderboard_widget.id)
        bonus_points = factories.BonusPointsFactory.create_batch(
            3,
            widget_id=leaderboard_widget.id,
            trigger=trigger,
            end_date=datetime.date.today() + datetime.timedelta(days=1),
        )
        response = user_client.get(
            f"{self.URL}{leaderboard_widget.id}/leaderboard-bonus-points/"
        )
        assert response.status_code == 200
        assert len(response.json()) == len(bonus_points)

    def test_leaderboard_widget_results_list_success(
        self, user_client, dashboard_with_user
    ):
        dashboard = dashboard_with_user(user_client.user)
        leaderboard_widget = factories.WidgetFactory(
            dashboard=dashboard,
            created_by=user_client.user.id,
            is_leaderboard_root=True,
        )
        leaderboard_results = factories.LeaderboardResultFactory.create_batch(
            3, widget_id=leaderboard_widget.id
        )
        response = user_client.get(
            f"{self.URL}{leaderboard_widget.id}/leaderboard-results/"
        )
        assert response.status_code == 200
        assert len(response.json()) == len(leaderboard_results)

    def test_convert_to_template_widget_success(self, user_client, dashboard_with_user):
        dashboard = dashboard_with_user(user_client.user)
        dashboard_template = factories.DashboardTemplateFactory(
            created_by=user_client.user.id
        )
        widget = factories.WidgetFactory(
            dashboard=dashboard, created_by=user_client.user.id
        )
        widget_category = factories.WidgetCategoryFactory()
        response = user_client.post(
            f"{self.URL}{widget.id}/convert-to-template",
            json={
                "widgetCategoryId": widget_category.id,
                "dashboardTemplateId": dashboard_template.id,
            },
        )
        assert response.status_code == 200

    def test_bulk_create_widgets_success(
        self, user_client, dashboard_with_user, migrate_templates
    ):
        dashboard = dashboard_with_user(user_client.user)
        with open("tests/fixtures/test_bulk_create_widgets_success.json", "r") as f:
            data = json.loads(f.read())

        data["dashboardId"] = dashboard.id
        response = user_client.post(f"{self.URL}bulk-create/", json=data)
        assert response.status_code == 200
