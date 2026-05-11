import logging
from typing import List

from core.dto.request.dashboard_activity import DashboardActivityRequestDto
from core.dto.request.formula import FormulaForWidgetTemplateDto
from core.dto.request.parameter import ParameterForWidgetTemplateDto
from core.dto.request.widget import UseTemplatedWidgetDto
from core.dto.request.widget_activity import WidgetActivityRequestDto
from core.dto.request.widget_settings import WidgetSettingsRequestDto
from core.models.dashboard import Dashboard
from core.models.dashboard_activity import DashboardActivityTypes
from core.models.widget_activity import WidgetActivityTypes
from core.services.background_tasks.copy_widget_template_to_widget import (
    copy_widget_template_to_widget,
)

logger = logging.getLogger(__name__)


def use_dashboard_templates(  # type: ignore
    user_id: int,
    service,
    dashboard: Dashboard,
) -> None:
    widget_templates = service.widget_template_repository.filter_by_dict(
        {"dashboard_template_id": dashboard.dashboard_template_id}, eager=True
    ).all()
    widget_schemas = []
    settings_schemas = []
    widget_order = service.widget_repository.filter_by_dict(
        {"dashboard_id": dashboard.id}
    ).count()
    for i, widget_template in enumerate(widget_templates, start=1):
        widget_schema = UseTemplatedWidgetDto.from_orm(widget_template)
        widget_schema.widget_template_uid = widget_template.uid
        widget_schema.dashboard_id = int(dashboard.id)
        widget_schema.created_by = user_id
        widget_schema.updated_by = None
        widget_schema.order = widget_order + i
        widget_settings = widget_schema.dict().get("settings")
        if widget_settings:
            widget_schema.settings = None
            settings_schema = WidgetSettingsRequestDto.parse_obj(widget_settings)
        else:
            settings_schema = WidgetSettingsRequestDto()  # type: ignore
        widget_schemas.append(widget_schema)
        settings_schemas.append(settings_schema)

    widgets = service.widget_repository.bulk_create_returning(
        [x.dict() for x in widget_schemas]
    )
    _create_widgets_added_activities(service, dashboard=dashboard, widgets=widgets)

    for settings_schema, widget in zip(settings_schemas, widgets):
        settings_schema.widget_id = widget.id
        settings_schema.created_by = None
    settings = service.widget_settings_repository.bulk_create(
        [x.dict() for x in settings_schemas]
    )

    parameter_schemas: List[ParameterForWidgetTemplateDto] = []
    formula_schemas: List[FormulaForWidgetTemplateDto] = []
    for widget_template, widget in zip(widget_templates, widgets):
        (
            widget_parameter_schemas,
            _,
            widget_formula_schemas,
        ) = copy_widget_template_to_widget(
            service,
            widget_template,
            widget.id,
            user_id,
            is_for_dashboard_template_copy=True,
        )
        parameter_schemas.extend(widget_parameter_schemas)
        formula_schemas.extend(widget_formula_schemas)

    service.parameter_repository.bulk_create([x.dict() for x in parameter_schemas])
    service.formula_repository.bulk_create([x.dict() for x in formula_schemas])
    logger.info(
        "Copied %d dashboard template parameters and %d formulas",
        len(parameter_schemas),
        len(formula_schemas),
    )


def _create_widgets_added_activities(service, dashboard, widgets):
    service.widget_activity_repository.bulk_create(
        [
            WidgetActivityRequestDto(
                widget_id=widget.id,
                activity_type=WidgetActivityTypes.widget_added,
                actor_id=dashboard.created_by,
                details={},
            )
            for widget in widgets
        ]
    )
    service.dashboard_activity_repository.bulk_create(
        [
            DashboardActivityRequestDto(
                dashboard_id=dashboard.id,
                activity_type=DashboardActivityTypes.widget_added,
                actor_id=widget.created_by,
                details={
                    "widgetId": widget.id,
                    "widgetName": widget.name,
                    "widgetTypeId": widget.type_id,
                },
            )
            for widget in widgets
        ]
    )
