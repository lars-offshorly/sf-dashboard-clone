from core.common.pagination import paginate
from core.dto.request.dashboard_activity import DashboardActivityRequestDto
from core.models import DashboardActivity, Widget, Dashboard
from core.models.dashboard_activity import DashboardActivityTypes
from core.repository.base_repository import BaseRepository


class DashboardActivityRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, DashboardActivity)

    def list(self, schema, eager=False, exclude_none=True):
        query = self.filter(schema, eager)
        widget_name_search = getattr(schema, "widget_name", None)
        if widget_name_search:
            query = query.filter(
                DashboardActivity.details.has_key("widgetName"),
                DashboardActivity.details["widgetName"].astext.ilike(
                    f"%{widget_name_search}%"
                ),
            )
        query = self.order_query(query, schema.ordering)

        return paginate(query, schema.page, schema.per_page)

    def create_widget_added_activity_schema(
        self, widget: Widget
    ) -> DashboardActivityRequestDto:
        return DashboardActivityRequestDto(
            dashboard_id=widget.dashboard_id,  # type: ignore
            activity_type=DashboardActivityTypes.widget_added,
            actor_id=widget.created_by,  # type: ignore
            details={
                "widgetId": widget.id,
                "widgetName": widget.name,
                "widgetTypeId": widget.type_id,
            },
        )

    def create_dashboard_name_was_changed_activity_schema(
        self, dashboard: Dashboard
    ) -> DashboardActivityRequestDto:
        return DashboardActivityRequestDto(
            dashboard_id=dashboard.id,  # type: ignore
            activity_type=DashboardActivityTypes.dashboard_name_was_changed,
            actor_id=dashboard.updated_by,  # type: ignore
            details={
                "name": dashboard.name,
            },
        )

    def create_widget_edited_activity_schema(
        self, widget: Widget, actor_id: int | None = None
    ) -> DashboardActivityRequestDto:
        return DashboardActivityRequestDto(
            dashboard_id=widget.dashboard_id,  # type: ignore
            actor_id=actor_id or widget.updated_by,  # type: ignore
            activity_type=DashboardActivityTypes.widget_edited,
            details={
                "widgetId": widget.id,
                "widgetName": widget.name,
                "widgetTypeId": widget.type_id,
            },
        )

    def create_widget_deleted_activity_schema(
        self, widget: Widget, actor_id: int
    ) -> DashboardActivityRequestDto:
        return DashboardActivityRequestDto(
            dashboard_id=widget.dashboard_id,  # type: ignore
            actor_id=actor_id,
            activity_type=DashboardActivityTypes.widget_deleted,
            details={
                "widgetId": widget.id,
                "widgetName": widget.name,
                "widgetTypeId": widget.type_id,
            },
        )
