from core.common.enum import WidgetFormulaTypes
from core.conf import settings
from core.data_migrations.client import JsonLoadClient
from core.dto.request.category import CategoryForDataMigrationDto
from core.dto.request.dashboard_template import DashboardTemplateForDataMigrationDto
from core.dto.request.dataset import DatasetForDataMigrationDto
from core.dto.request.formula import FormulaForDataMigrationDto
from core.dto.request.parameter import ParameterForDataMigrationDto
from core.dto.request.widget_category import WidgetCategoryForDataMigrationDto
from core.dto.request.widget_settings import SettingsForDataMigrationDto
from core.dto.request.widget_template import WidgetTemplateForDataMigrationDto
from core.dto.request.widget_type import WidgetTypeForDataMigrationDto
from core.models import Dataset
from core.repository import WidgetRepository
from core.repository.category import CategoryRepository
from core.repository.dashboard import DashboardRepository
from core.repository.dashboard_template import DashboardTemplateRepository
from core.repository.dataset import DatasetRepository
from core.repository.formula import FormulaRepository
from core.repository.parameter import ParameterRepository
from core.repository.widget_category import WidgetCategoryRepository
from core.repository.widget_settings import WidgetSettingsRepository
from core.repository.widget_template import WidgetTemplateRepository
from core.repository.widget_type import WidgetTypeRepository
from core.util.tenant_utils import TenantSession


class MigrateManager:
    def __init__(
        self,
        client: JsonLoadClient,
        session: TenantSession,
        update_existing_instances=False,
    ):
        self.client = client
        self.session = session
        self.update_existing_instances = update_existing_instances
        self.repositories = {
            "dataset": DatasetRepository(session),
            "formula": FormulaRepository(session),
            "category": CategoryRepository(session),
            "dashboard": DashboardRepository(session),
            "widget": WidgetRepository(session),
            "parameter": ParameterRepository(session),
            "widget_type": WidgetTypeRepository(session),
            "widget_settings": WidgetSettingsRepository(session),
            "widget_template": WidgetTemplateRepository(session),
            "widget_category": WidgetCategoryRepository(session),
            "dashboard_template": DashboardTemplateRepository(session),
        }
        self.schemas = {
            "category": CategoryForDataMigrationDto,
            "widget_type": WidgetTypeForDataMigrationDto,
            "dataset": DatasetForDataMigrationDto,
            "widget_category": WidgetCategoryForDataMigrationDto,
            "formula": FormulaForDataMigrationDto,
            "widget_settings": SettingsForDataMigrationDto,
            "widget_template": WidgetTemplateForDataMigrationDto,
            "parameter": ParameterForDataMigrationDto,
            "dashboard_template": DashboardTemplateForDataMigrationDto,
        }

    def create_categories(self):
        self._create_entities(self.client.get_categories, "category")

    def create_widget_types(self):
        self._create_entities(self.client.get_widget_types, "widget_type")

    def create_widget_categories(self):
        self._create_entities(self.client.get_widget_categories, "widget_category")

    def create_dashboard_templates(self):
        self._create_entities(self.client.get_dashboard_templates, "dashboard_template")

    def create_widget_templates_with_uid(self):
        self._create_widget_templates()

    def delete_widget_templates(self):
        self._delete_entities_created_by_non_admin("widget_template")

    def _delete_entities_created_by_non_admin(self, entity_type):
        entity_repository = self.repositories[entity_type]
        entities = entity_repository.filter_by_dict(
            {"created_by__ne": settings.ADMIN_USER_ID}
        )
        entity_repository.bulk_delete([e.id for e in entities])

    def _get_instance_id(self, entity_type, value):
        if value is None:
            return None
        obj = (
            self.repositories[entity_type]
            .filter_by_dict({})
            .filter_by(external_id=value)
            .first()
        )
        if (
            obj
            and entity_type in {"widget_settings", "formula", "dataset", "parameter"}
            and obj.widget_id
        ):
            return "widget_id"
        return obj.id if obj else None

    def _create_or_update_instance(self, entity_type, data):
        repository = self.repositories[entity_type]
        instance_id = self._get_instance_id(entity_type, data.get("external_id"))
        if entity_type == "widget_type":
            widget_type = repository.filter_by_dict({"name": data.get("name")}).first()
            if widget_type:
                instance_id = widget_type.id

        if instance_id and instance_id != "widget_id":
            if self.update_existing_instances and entity_type in {
                "widget_template",
                "dashboard_template",
            }:
                self._update_names_of_existing_widgets_or_dashboards(
                    entity_type, instance_id, data
                )
            return repository.update(instance_id, self.schemas[entity_type](**data))
        else:
            return repository.create(self.schemas[entity_type](**data))

    def _update_names_of_existing_widgets_or_dashboards(
        self, entity_type, instance_id, update_data
    ):
        schema = self.schemas[entity_type](**update_data)

        templates_repository, instances_repository = (
            (self.repositories["widget_template"], self.repositories["widget"])
            if entity_type == "widget_template"
            else (
                self.repositories["dashboard_template"],
                self.repositories["dashboard"],
            )
        )

        template_before = templates_repository.filter_by_dict(
            {"id": instance_id}
        ).first()
        if not template_before or schema.name == template_before.name:
            return

        updated_objects_count = 0
        if entity_type == "dashboard_template":
            instances_for_update = instances_repository.filter_by_dict(
                {"dashboard_template_id": instance_id, "name__eq": template_before.name}
            )
            updated_objects_count = instances_for_update.count()
            instances_for_update.update({"name": schema.name})
        elif schema.dashboard_template_id:
            dashboards = (
                self.repositories["dashboard"]
                .filter_by_dict({"dashboard_template_id": schema.dashboard_template_id})
                .all()
            )
            instances_for_update = instances_repository.filter_by_dict(
                {
                    "dashboard_id__in": [d.id for d in dashboards],
                    "name__eq": template_before.name,
                }
            )
            updated_objects_count = instances_for_update.count()
            instances_for_update.update({"name": schema.name})

        if updated_objects_count:
            print(
                f"Updated {updated_objects_count} {entity_type}'s renamed {template_before.name} -> {schema.name}"
            )

    def _create_entities(self, entity_getter, entity_type):
        all_entities = entity_getter()

        for data in all_entities:
            if entity_type in {"widget_category", "dashboard_template"}:
                data["categoryId"] = self._get_instance_id(
                    "category", data.get("categoryId")
                )
            data = self._prepare_instance_data(data, data["id"])

            if entity_type == "dashboard_template":
                widget_templates_data = data.pop("widget_templates")

            instance = self._create_or_update_instance(entity_type, data)

            if entity_type == "dashboard_template":
                self._create_widget_templates(widget_templates_data, instance.id)

    def _create_widget_templates(
        self, widget_templates_data=None, dashboard_template_id=None
    ):
        if not dashboard_template_id and not widget_templates_data:
            widget_templates_data = self.client.get_widget_templates_by_uid()

        for data in widget_templates_data:
            data["dashboardTemplateId"] = dashboard_template_id
            data["typeId"] = self._get_instance_id("widget_type", data.get("typeId"))
            data["widgetCategoryId"] = self._get_instance_id(
                "widget_category", data.get("widgetCategoryId")
            )
            data = self._prepare_instance_data(data, data["id"])

            settings_data = data.pop("settings")
            widget_template = self._create_or_update_instance("widget_template", data)

            self._create_configs(widget_template, data.get("datasets", []), "dataset")
            self._create_configs(
                widget_template, data.get("parameters", []), "parameter"
            )
            self._create_configs(widget_template, [settings_data], "widget_settings")
            self._create_configs(widget_template, data.get("formula", []), "formula")

    def _create_configs(self, widget_template, configs_data, config_type):
        for data in configs_data:
            config_id = data.get("id") or widget_template.id
            if (
                config_type == "formula"
                and data["type"] == WidgetFormulaTypes.DATASET.value
            ):
                dataset = (
                    self.repositories["dataset"]
                    .filter_by_dict({})
                    .filter(Dataset.external_id == int(data["value"]))
                    .first()
                )
                data["value"] = dataset.id if dataset else None
            data["widgetTemplateId"] = widget_template.id
            data = self._prepare_instance_data(data, config_id)

            self._create_or_update_instance(config_type, data)

    def _prepare_instance_data(self, data, instance_id):
        data.update(
            updatedBy=None,
            createdBy=settings.ADMIN_USER_ID,
            external_id=int(instance_id),
        )
        return data
