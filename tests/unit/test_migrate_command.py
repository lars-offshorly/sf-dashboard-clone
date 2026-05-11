import json
from core.models import (
    WidgetTemplate,
    DashboardTemplate,
    WidgetType,
    Dataset,
    Parameter,
    Formula,
    Category,
    WidgetCategory,
)
from core.repository import (
    WidgetTemplateRepository,
    DashboardTemplateRepository,
    WidgetTypeRepository,
    DatasetRepository,
    ParameterRepository,
    FormulaRepository,
    CategoryRepository,
    WidgetCategoryRepository,
)
from core.commands.templates import migrate


def test_migrate_command(client, monkeypatch, db_session):
    migrate(session=db_session)

    with open("core/data_migrations/dev_dashboard_data.json") as f:
        dashboard_data = json.loads(f.read())

    categories_count = len(dashboard_data["categories"])
    widget_categories_count = len(dashboard_data["widget_categories"])
    widget_types_count = len(dashboard_data["widget_types"])
    dashboard_templates_count = len(dashboard_data["dashboard_templates"])
    widget_templates_count = sum(
        len(dashboard_template["widget_templates"])
        for dashboard_template in dashboard_data["dashboard_templates"]
    )
    parameters_count = sum(
        len(widget_template["parameters"])
        for dashboard_template in dashboard_data["dashboard_templates"]
        for widget_template in dashboard_template["widget_templates"]
    )
    datasets_count = sum(
        len(widget_template["datasets"])
        for dashboard_template in dashboard_data["dashboard_templates"]
        for widget_template in dashboard_template["widget_templates"]
    )
    formula_count = sum(
        len(widget_template["formula"])
        for dashboard_template in dashboard_data["dashboard_templates"]
        for widget_template in dashboard_template["widget_templates"]
    )
    repositories = {
        WidgetTemplate: WidgetTemplateRepository(db_session),
        DashboardTemplate: DashboardTemplateRepository(db_session),
        WidgetType: WidgetTypeRepository(db_session),
        Dataset: DatasetRepository(db_session),
        Parameter: ParameterRepository(db_session),
        Formula: FormulaRepository(db_session),
        Category: CategoryRepository(db_session),
        WidgetCategory: WidgetCategoryRepository(db_session),
    }
    assert categories_count == repositories[Category].filter_by_dict({}).count()
    assert (
        widget_categories_count
        == repositories[WidgetCategory].filter_by_dict({}).count()
    )
    assert widget_types_count == repositories[WidgetType].filter_by_dict({}).count()
    assert (
        dashboard_templates_count
        == repositories[DashboardTemplate].filter_by_dict({}).count()
    )
    assert (
        widget_templates_count
        == repositories[WidgetTemplate].filter_by_dict({}).count()
    )
    assert parameters_count == repositories[Parameter].filter_by_dict({}).count()
    assert datasets_count == repositories[Dataset].filter_by_dict({}).count()
    assert formula_count == repositories[Formula].filter_by_dict({}).count()
