from typing import Optional

from fastapi import Depends
from sqlalchemy.orm import Session, joinedload

from core.common.pagination import paginate
from core.dto.request.widget import UseTemplatedWidgetDto
from core.dto.request.widget_activity import WidgetActivityRequestDto
from core.dto.request.widget_category import WidgetCategoryRequestDto
from core.dto.request.widget_settings import (
    SettingsForWidgetTemplateDto,
    WidgetSettingsRequestDto,
)
from core.dto.request.widget_template import (
    FilterSuggestedWidgetTemplateDto,
    WidgetTemplateRequestDto,
)
from core.exceptions import ValidationError
from core.models import (
    Category,
    Dashboard,
    DashboardTemplate,
    WidgetCategory,
    WidgetTemplate,
)
from core.models.commons.database import get_db
from core.models.widget_activity import WidgetActivityTypes
from core.repository import (
    DashboardRepository,
    DashboardTemplateRepository,
    DatasetRepository,
    FormulaRepository,
    ParameterRepository,
    WidgetRepository,
    WidgetSettingsRepository,
    WidgetTemplateRepository,
)
from core.repository.widget_activity import WidgetActivityRepository
from core.repository.widget_category import WidgetCategoryRepository
from core.services.base_service import BaseService


class WidgetTemplateService(BaseService):
    def __init__(
        self,
        widget_template_repository: WidgetTemplateRepository,
        dataset_repository: DatasetRepository,
        widget_settings_repository: WidgetSettingsRepository,
        parameter_repository: ParameterRepository,
        formula_repository: FormulaRepository,
        widget_category_repository: WidgetCategoryRepository,
        dashboard_repository: DashboardRepository,
        dashboard_template_repository: DashboardTemplateRepository,
        widget_repository: WidgetRepository,
        widget_activity_repository: WidgetActivityRepository,
        session: Session,
    ):
        self.widget_template_repository = widget_template_repository
        self.dataset_repository = dataset_repository
        self.widget_settings_repository = widget_settings_repository
        self.parameter_repository = parameter_repository
        self.formula_repository = formula_repository
        self.widget_category_repository = widget_category_repository
        self.dashboard_repository = dashboard_repository
        self.dashboard_template_repository = dashboard_template_repository
        self.widget_repository = widget_repository
        self.widget_activity_repository = widget_activity_repository
        self.session = session
        super().__init__(widget_template_repository)

    def get_widget_templates(self, schema, user_id: Optional[int]):
        if schema.widget_category_id and self.widget_category_repository.read_by_id(
            schema.widget_category_id
        ).name.lower() in {"personal", "custom"}:
            schema.created_by = user_id
        return self.get_list(schema, eager=True)

    def add_with_settings(self, schema):
        if not schema.widget_category_id:
            raise ValidationError(detail="widgetCategoryId is required")
        widget_template_settings = schema.dict().get("settings")
        if widget_template_settings:
            schema.settings = None
            settings_schema = SettingsForWidgetTemplateDto.parse_obj(
                widget_template_settings
            )
        else:
            settings_schema = SettingsForWidgetTemplateDto()
        widget_template = super().add(schema)
        settings_schema.widget_template_id = widget_template.id
        self.widget_settings_repository.create(settings_schema)
        return widget_template

    def change_settings(self, id_, schema):
        widget_template_settings = self.widget_settings_repository.filter_by_dict(
            {"widget_template_id": id_}
        )
        if widget_template_settings.first():
            self.widget_settings_repository.update(
                widget_template_settings.first().id, schema
            )
        else:
            settings_schema = SettingsForWidgetTemplateDto(widget_template_id=id_)
            settings_schema.height = (
                schema.height if schema.height else settings_schema.height
            )
            settings_schema.width = (
                schema.width if schema.width else settings_schema.width
            )
            self.widget_settings_repository.create(settings_schema)
        return self.widget_template_repository.read_by_id(id_)

    def share(self, widget_template_id, schema):
        if (
            self.widget_template_repository.filter_by_dict(
                {"parent_id": widget_template_id, "created_by__in": schema.shared_to}
            ).count()
            > 0
        ):
            raise ValidationError(
                detail="Widget already shared to some of these users."
            )

    def use(self, id_, schema, user_id):
        dashboard = self.dashboard_repository.read_by_id(schema.dashboard_id)
        if dashboard.created_by != user_id:
            raise ValidationError(detail="Dashboard does not belong to user.")
        widget_template = self.widget_template_repository.read_by_id(id_)
        widget_schema = UseTemplatedWidgetDto.from_orm(widget_template)
        widget_schema.dashboard_id = dashboard.id
        widget_schema.created_by = user_id
        widget_schema.order = schema.order or (
            self.widget_repository.filter_by_dict(
                {"dashboard_id": schema.dashboard_id}
            ).count()
            + 1
        )
        widget_settings = widget_schema.dict().get("settings")
        widget_settings["height"] = schema.settings.height
        widget_settings["width"] = schema.settings.width
        widget_settings["x_axis"] = schema.settings.x_axis
        widget_settings["y_axis"] = schema.settings.y_axis
        if widget_settings:
            widget_schema.settings = None
            settings_schema = WidgetSettingsRequestDto.parse_obj(widget_settings)
        else:
            settings_schema = WidgetSettingsRequestDto()
        widget = self.widget_repository.create(widget_schema)

        settings_schema.widget_id = widget.id
        self.widget_settings_repository.create(settings_schema)

        self.widget_activity_repository.create(
            WidgetActivityRequestDto(
                widget_id=widget.id,
                activity_type=WidgetActivityTypes.widget_added,
                actor_id=user_id,
                details={},
            )
        )
        return widget

    def save_to_libraries(self, widget_id, schema, user_id):
        widget = self.widget_repository.read_by_id(widget_id)
        widget_template_schema = WidgetTemplateRequestDto.from_orm(widget)
        # set new name, details and icon fields for widget template schema
        for key, value in schema.dict(exclude_none=True).items():
            setattr(widget_template_schema, key, value)
        # assign "personal" category
        widget_template_schema.widget_category_id = self.get_category("Personal").id
        widget_template_schema.created_by = user_id
        return self.add_with_settings(widget_template_schema)

    def convert_to_widget_template(self, widget_id, schema, user_id):
        widget = self.widget_repository.read_by_id(widget_id)
        widget_template_schema = WidgetTemplateRequestDto.from_orm(widget)
        for key, value in schema.dict(exclude_none=True).items():
            setattr(widget_template_schema, key, value)
        widget_template_schema.created_by = user_id
        return self.add_with_settings(widget_template_schema)

    def get_category(self, name):
        category = self.widget_category_repository.filter_by_dict(
            {"name": name}
        ).first()
        if not category:
            category = self.widget_category_repository.create(
                WidgetCategoryRequestDto(name=name)
            )
        return category

    def get_shared_users(self, id_):
        users = []
        for widget_template in self.widget_template_repository.filter_by_dict(
            {"parent_id": id_}
        ).all():
            users.append(widget_template.created_by)
        return users

    def remove_shared_users(self, id_, schema):
        widget_templates = self.widget_template_repository.filter_by_dict(
            {"parent_id": id_, "created_by__in": schema.ids}
        )
        if len(schema.ids) != widget_templates.count():
            raise ValidationError(detail="Array contains wrong values.")
        self.widget_template_repository.bulk_delete(
            [widget_template.id for widget_template in widget_templates.all()]
        )

    def stop_sharing(self, id_):
        widget_templates = self.widget_template_repository.filter_by_dict(
            {"parent_id": id_}
        )
        self.widget_template_repository.bulk_delete(
            [widget_template.id for widget_template in widget_templates.all()]
        )

    def can_use_widget_template(self, id_, user):
        return bool(
            self.widget_template_repository.filter_by_dict(
                {"id": id_, "created_by__ne": user.id}
            )
            .join(WidgetCategory)
            .filter(WidgetCategory.name.in_(["Personal", "Custom"]))
            .all()
        )

    def get_suggested_widget_templates(self, schema: FilterSuggestedWidgetTemplateDto):
        query = self.session.query(WidgetTemplate)
        for eager in getattr(WidgetTemplate, "eagers", []):
            query = query.options(joinedload(getattr(WidgetTemplate, eager)))

        query = (
            query.join(WidgetCategory)
            .join(Category)
            .join(DashboardTemplate)
            .join(Dashboard)
            .filter(Dashboard.id == schema.dashboard_id)
        )

        self.widget_template_repository.order_query(query, schema.ordering)
        return paginate(query, schema.page, schema.per_page)


def get_widget_template_service(db=Depends(get_db)):
    widget_template_repository = WidgetTemplateRepository(db)
    widget_repository = WidgetRepository(db)
    dataset_repository = DatasetRepository(db)
    widget_settings_repository = WidgetSettingsRepository(db)
    parameter_repository = ParameterRepository(db)
    formula_repository = FormulaRepository(db)
    widget_category_repository = WidgetCategoryRepository(db)
    dashboard_repository = DashboardRepository(db)
    dashboard_template_repository = DashboardTemplateRepository(db)
    widget_activity_repository = WidgetActivityRepository(db)
    return WidgetTemplateService(
        widget_template_repository=widget_template_repository,
        dataset_repository=dataset_repository,
        widget_settings_repository=widget_settings_repository,
        parameter_repository=parameter_repository,
        formula_repository=formula_repository,
        widget_category_repository=widget_category_repository,
        dashboard_repository=dashboard_repository,
        dashboard_template_repository=dashboard_template_repository,
        widget_repository=widget_repository,
        widget_activity_repository=widget_activity_repository,
        session=db,
    )
