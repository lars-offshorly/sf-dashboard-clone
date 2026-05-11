from core.dto.request.widget import WidgetRequestDto
from core.dto.request.widget_settings import WidgetSettingsRequestDto
from core.services.background_tasks.copy_widget_to_widget import copy_widget_to_widget
from core.services.dashboard import DashboardService


def duplicate_dashboard_widgets(
    dashboard_service: DashboardService,
    old_dashboard_id: int,
    new_dashboard_id: int,
    user_id: int,
):
    widgets = dashboard_service.widget_repository.filter_by_dict(
        {"dashboard_id": old_dashboard_id}
    )
    for widget in widgets.all():
        new_widget_schema = WidgetRequestDto.from_orm(widget)
        new_widget_schema.created_by = user_id
        new_widget_schema.updated_by = None
        new_widget_schema.dashboard_id = new_dashboard_id
        widget_settings = new_widget_schema.dict().get("settings")
        if widget_settings:
            new_widget_schema.settings = None
            settings_schema = WidgetSettingsRequestDto.parse_obj(widget_settings)
        else:
            settings_schema = WidgetSettingsRequestDto()  # type: ignore
        new_widget = dashboard_service.widget_repository.create(new_widget_schema)
        settings_schema.widget_id = new_widget.id
        dashboard_service.widget_settings_repository.create(settings_schema)

        # create dataset, formula and parameters
        copy_widget_to_widget(dashboard_service, widget.id, new_widget.id, user_id)
