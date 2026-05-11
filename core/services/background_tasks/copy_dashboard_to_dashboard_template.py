from core.dto.request.widget_settings import SettingsForWidgetTemplateDto
from core.dto.request.widget_template import WidgetTemplateRequestDto
from core.models import Category, DashboardTemplate
from core.services.background_tasks.copy_widget_to_widget_template import (
    copy_widget_to_widget_template,
)


def copy_dashboard_to_dashboard_template(
    service,
    dashboard_id: int,
    dashboard_template: DashboardTemplate,
    user_id: int,
):
    widgets = service.widget_repository.filter_by_dict({"dashboard_id": dashboard_id})
    for widget in widgets.all():
        widget_template_schema = WidgetTemplateRequestDto.from_orm(widget)
        widget_template_schema.created_by = user_id
        widget_template_schema.updated_by = None
        widget_template_schema.dashboard_template_id = dashboard_template.id  # type: ignore
        widget_template_schema.widget_category_id = (
            dashboard_template.category.widget_category.id
        )
        widget_template_settings = widget_template_schema.dict().get("settings")
        if widget_template_settings:
            widget_template_schema.settings = None
            settings_schema = SettingsForWidgetTemplateDto.parse_obj(
                widget_template_settings
            )
        else:
            settings_schema = SettingsForWidgetTemplateDto()  # type: ignore
        widget_template = service.widget_template_repository.create(
            widget_template_schema
        )
        settings_schema.widget_template_id = widget_template.id
        service.widget_settings_repository.create(settings_schema)
        copy_widget_to_widget_template(service, widget.id, widget_template.id, user_id)
