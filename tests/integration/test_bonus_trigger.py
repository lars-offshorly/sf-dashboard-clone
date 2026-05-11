import pytest

from core.common.enum import BonusTriggerTypes
from tests import factories
from tests.utils import IntegrationTest


class TestBonusTrigger(IntegrationTest):
    URL = "/api/v1/bonus-triggers/"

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
    def bonus_trigger_create_data(self):
        return {
            "name": "BonusTrigger 1",
            "type": BonusTriggerTypes.RANK_EQ_N_FOR_N_DAYS.value,
            "conditionDays": 3,
            "conditionValue": 1,
            "durationDays": 5,
            "operation": "addition",
            "points": 15,
        }

    def test_bonus_trigger_list_success(self, user_client, widget_with_user):
        widget = widget_with_user(user_client.user)
        bonus_triggers = factories.BonusTriggerFactory.create_batch(3, widget=widget)
        response = user_client.get(self.URL, params={"widgetId": widget.id})
        assert response.status_code == 200
        assert len(response.json()["results"]) == len(bonus_triggers)

    def test_bonus_trigger_create_success(
        self, user_client, widget_with_user, bonus_trigger_create_data
    ):
        widget = widget_with_user(user_client.user)
        bonus_trigger_create_data["widgetId"] = widget.id
        response = user_client.post(self.URL, json=bonus_trigger_create_data)
        assert response.status_code == 200

    def test_bonus_trigger_create_widget_activity_created(
        self, user_client, widget_with_user, bonus_trigger_create_data
    ):
        widget = widget_with_user(user_client.user)
        bonus_trigger_create_data["widgetId"] = widget.id
        create_response = user_client.post(self.URL, json=bonus_trigger_create_data)

        widget_activity_response = user_client.get(
            f"/api/v1/widgets/{widget.id}/activities"
        )
        assert widget_activity_response.status_code == 200
        assert len(widget_activity_response.json()["results"]) == 1

    def test_bonus_trigger_get_success(self, user_client, widget_with_user):
        widget = widget_with_user(user_client.user)
        bonus_trigger = factories.BonusTriggerFactory(
            widget=widget, created_by=user_client.user.id
        )
        response = user_client.get(f"{self.URL}{bonus_trigger.id}")
        assert response.status_code == 200

    def test_bonus_trigger_update_success(self, user_client, widget_with_user):
        widget = widget_with_user(user_client.user)
        bonus_trigger = factories.BonusTriggerFactory(
            widget=widget, created_by=user_client.user.id
        )
        response = user_client.patch(
            f"{self.URL}{bonus_trigger.id}", json={"points": 2}
        )
        assert response.status_code == 200

    def test_bonus_trigger_update_widget_activitiy_created(
        self, user_client, widget_with_user
    ):
        widget = widget_with_user(user_client.user)
        bonus_trigger = factories.BonusTriggerFactory(
            widget=widget, created_by=user_client.user.id
        )
        update_response = user_client.patch(
            f"{self.URL}{bonus_trigger.id}", json={"points": 2}
        )

        widget_activity_response = user_client.get(
            f"api/v1/widgets/{widget.id}/activities"
        )
        assert widget_activity_response.status_code == 200
        assert len(widget_activity_response.json()["results"]) == 1

    def test_bonus_trigger_delete_widget_activity_created(
        self, user_client, widget_with_user, bonus_trigger_create_data
    ):
        widget = widget_with_user(user_client.user)
        bonus_trigger = factories.BonusTriggerFactory(
            widget=widget, created_by=user_client.user.id
        )
        delete_response = user_client.delete(f"{self.URL}{bonus_trigger.id}")

        widget_activity_response = user_client.get(
            f"/api/v1/widgets/{widget.id}/activities"
        )
        assert widget_activity_response.status_code == 200
        assert len(widget_activity_response.json()["results"]) == 1

    def test_bonus_trigger_delete_success(self, user_client, widget_with_user):
        widget = widget_with_user(user_client.user)
        bonus_trigger = factories.BonusTriggerFactory(
            widget=widget, created_by=user_client.user.id
        )
        response = user_client.delete(f"{self.URL}{bonus_trigger.id}")
        assert response.status_code == 200

        list_response = user_client.get(f"{self.URL}?widgetId={widget.id}")
        assert not list_response.json()["results"]
        assert not list_response.json()["count"]
