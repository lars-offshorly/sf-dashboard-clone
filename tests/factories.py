import factory
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from core.common.enum import (
    Modules,
    DashboardModules,
    BonusTriggerTypes,
    BonusTriggerOperations,
    WidgetFormulaTypes,
    FilterFieldTypes,
    Integrations,
)
from core.models import (
    Dashboard,
    DashboardUser,
    Folder,
    EditSession,
    Category,
    Widget,
    WidgetType,
    WidgetInsight,
    WidgetSettings,
    BonusPoints,
    BonusTrigger,
    LeaderboardResult,
    DashboardTemplate,
    WidgetCategory,
    Dataset,
    WidgetTemplate,
    Parameter,
    Formula,
    DataSource,
    FilterField,
    AutoAccept,
    IntegrationCredentials,
    DashboardActivity,
)
from core.models.dashboard_user import (
    SharedDashboardRoles,
    DashboardTypes,
    SharedDashboardStatuses,
)
from tests.conftest import TEST_DATABASE_URL

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(expire_on_commit=False, bind=engine)


def get_factory_session():
    return TestingSessionLocal()


class SQLAlchemyModelFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        abstract = True
        sqlalchemy_session = TestingSessionLocal()
        sqlalchemy_session_persistence = "commit"


class DashboardFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Dashboard

    name = factory.Sequence(lambda n: f"Dashboard {n}")
    module = DashboardModules.dashboards
    created_by = factory.Sequence(lambda n: n)
    color = factory.Faker("color")


class DashboardTemplateFactory(DashboardFactory):
    class Meta:
        model = DashboardTemplate


class DashboardUserFactory(SQLAlchemyModelFactory):
    class Meta:
        model = DashboardUser

    user_id = factory.Sequence(lambda n: n)
    dashboard_id = factory.Sequence(lambda n: n)
    role = SharedDashboardRoles.OWNER
    type_ = DashboardTypes.PERSONAL
    status = SharedDashboardStatuses.ACCEPTED
    shared_by = factory.SelfAttribute("user_id")
    created_by = factory.SelfAttribute("user_id")
    position = 0


class WidgetTypeFactory(SQLAlchemyModelFactory):
    class Meta:
        model = WidgetType

    id = factory.Sequence(lambda n: n)
    name = factory.Sequence(lambda n: f"Widget Type {n}")
    icon = factory.Sequence(lambda n: f"Icon {n}")


class WidgetFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Widget

    created_by = factory.Sequence(lambda n: n)
    name = factory.Sequence(lambda n: f"Widget {n}")
    order = 1
    type_ = factory.SubFactory(WidgetTypeFactory)
    type_id = factory.SelfAttribute("type_.id")
    dashboard = factory.SubFactory(DashboardFactory)
    dashboard_id = factory.SelfAttribute("dashboard.id")
    is_leaderboard_root = False


class WidgetTemplateFactory(SQLAlchemyModelFactory):
    class Meta:
        model = WidgetTemplate

    created_by = factory.Sequence(lambda n: n)
    name = factory.Sequence(lambda n: f"Widget {n}")
    type_ = factory.SubFactory(WidgetTypeFactory)
    type_id = factory.SelfAttribute("type_.id")
    dashboard_template = factory.SubFactory(DashboardTemplateFactory)
    dashboard_template_id = factory.SelfAttribute("dashboard_template.id")


class WidgetSettingsFactory(SQLAlchemyModelFactory):
    class Meta:
        model = WidgetSettings

    widget_id = factory.Sequence(lambda n: n)
    height = 0
    width = 0


class WidgetInsightFactory(SQLAlchemyModelFactory):
    class Meta:
        model = WidgetInsight

    widget_id = factory.Sequence(lambda n: n)
    data = factory.Faker("json")


class BonusTriggerFactory(SQLAlchemyModelFactory):
    class Meta:
        model = BonusTrigger

    widget_id = factory.Sequence(lambda n: n)
    type = BonusTriggerTypes.RANK_EQ_N_FOR_N_DAYS
    operation = BonusTriggerOperations.ADDITION
    created_by = factory.Sequence(lambda n: n)
    points = 0


class BonusPointsFactory(SQLAlchemyModelFactory):
    class Meta:
        model = BonusPoints

    widget_id = factory.Sequence(lambda n: n)
    trigger = factory.SubFactory(BonusTriggerFactory)
    trigger_id = factory.SelfAttribute("trigger.id")
    user_id = factory.Sequence(lambda n: n)
    points = 0
    end_date = factory.Faker("date")


class LeaderboardResultFactory(SQLAlchemyModelFactory):
    class Meta:
        model = LeaderboardResult

    widget_id = factory.Sequence(lambda n: n)
    user_id = factory.Sequence(lambda n: n)
    date = factory.Faker("date")
    rank = 0
    points = 0


class EditSessionFactory(SQLAlchemyModelFactory):
    class Meta:
        model = EditSession

    id = factory.Sequence(lambda n: n)
    editor_id = factory.Sequence(lambda n: n)
    dashboard_id = factory.Sequence(lambda n: n)
    updated_at = None


class FolderFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Folder

    created_by = factory.Sequence(lambda n: n)
    color = factory.Faker("color")
    name = factory.Sequence(lambda n: f"Folder {n}")


class DataSourceFactory(SQLAlchemyModelFactory):
    class Meta:
        model = DataSource

    created_by = factory.Sequence(lambda n: n)
    color = factory.Faker("color")
    name = factory.Sequence(lambda n: f"Data Source {n}")
    module = Modules.tickets.value


class FilterFieldFactory(SQLAlchemyModelFactory):
    class Meta:
        model = FilterField

    name = factory.Sequence(lambda n: f"Filter Field {n}")
    type_ = FilterFieldTypes.STATIC
    data_source = factory.SubFactory(DataSourceFactory)
    data_source_id = factory.SelfAttribute("data_source.id")


class CategoryFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Category

    name = factory.Sequence(lambda n: f"Category {n}")


class WidgetCategoryFactory(SQLAlchemyModelFactory):
    class Meta:
        model = WidgetCategory

    name = factory.Sequence(lambda n: f"Widget Category {n}")
    category = factory.SubFactory(CategoryFactory)
    category_id = factory.SelfAttribute("category.id")


class DatasetFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Dataset

    name = factory.Sequence(lambda n: f"Dataset {n}")
    module = Modules.hr_hub
    widget_id = factory.SelfAttribute("widget.id")
    widget = factory.SubFactory(WidgetFactory)
    widget_template_id = None
    created_by = factory.Sequence(lambda n: n)
    data_source = factory.Faker("word")


class ParameterFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Parameter

    name = factory.Sequence(lambda n: f"Parameter {n}")
    fields = factory.Sequence(lambda n: [f"field-{n + 1}" for _ in range(5)])
    widget_id = factory.SelfAttribute("widget.id")
    widget = factory.SubFactory(WidgetFactory)
    widget_template_id = None


class FormulaFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Formula

    widget_id = factory.SelfAttribute("widget.id")
    widget = factory.SubFactory(WidgetFactory)
    widget_template_id = None
    type_ = WidgetFormulaTypes.NUMBER
    value = ""


class AutoAcceptFactory(SQLAlchemyModelFactory):
    class Meta:
        model = AutoAccept

    user_id = factory.Sequence(lambda n: n)
    auto_accept_all = True
    accept_from = []  # type: ignore


class IntegrationCredentialsFactory(SQLAlchemyModelFactory):
    class Meta:
        model = IntegrationCredentials

    created_by = factory.Sequence(lambda n: n)
    integration = Integrations.SALESFORCE


class DashboardActivityFactory(SQLAlchemyModelFactory):
    class Meta:
        model = DashboardActivity

    dashboard_id = factory.Sequence(lambda n: n)
    actor_id = factory.Sequence(lambda n: n)
    activity_type = None
    details = None
