from dependency_injector import containers, providers

from core.conf import settings
from core.models.commons.database import Database
from core.repository import (
    CategoryRepository,
    DashboardRepository,
    DashboardTemplateRepository,
    DashboardUserRepository,
    DatasetRepository,
    FolderRepository,
    WidgetRepository,
    WidgetTypeRepository,
)
from core.services.category import CategoryService
from core.services.dashboard import DashboardService
from core.services.dashboard_template import DashboardTemplateService
from core.services.dashboard_user import DashboardUserService
from core.services.dataset import DatasetService
from core.services.folder import FolderService
from core.services.widget import WidgetService
from core.services.widget_type import WidgetTypeService


class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(
        modules=[
            "v1.endpoints.folder",
            "v1.endpoints.dashboard",
            "v1.endpoints.dashboard_template",
            "v1.endpoints.category",
            "v1.endpoints.dashboard_user",
            "v1.endpoints.widget_type",
            "v1.endpoints.widget",
            "v1.endpoints.dataset",
        ]
    )

    db = providers.Singleton(Database, db_url=settings.DATABASE_URL)

    folder_repository = providers.Factory(
        FolderRepository, session_factory=db.provided.session
    )
    dashboard_repository = providers.Factory(
        DashboardRepository, session_factory=db.provided.session
    )
    dashboard_template_repository = providers.Factory(
        DashboardTemplateRepository, session_factory=db.provided.session
    )
    category_repository = providers.Factory(
        CategoryRepository, session_factory=db.provided.session
    )
    dashboard_user_repository = providers.Factory(
        DashboardUserRepository, session_factory=db.provided.session
    )
    widget_type_repository = providers.Factory(
        WidgetTypeRepository, session_factory=db.provided.session
    )
    widget_repository = providers.Factory(
        WidgetRepository, session_factory=db.provided.session
    )
    dataset_repository = providers.Factory(
        DatasetRepository, session_factory=db.provided.session
    )

    folder_service = providers.Factory(
        FolderService, folder_repository=folder_repository
    )
    dashboard_service = providers.Factory(
        DashboardService, dashboard_repository=dashboard_repository
    )
    dashboard_template_service = providers.Factory(
        DashboardTemplateService,
        dashboard_template_repository=dashboard_template_repository,
    )
    category_service = providers.Factory(
        CategoryService, category_repository=category_repository
    )
    dashboard_user_service = providers.Factory(
        DashboardUserService, dashboard_user_repository=dashboard_user_repository
    )
    widget_type_service = providers.Factory(
        WidgetTypeService, widget_type_repository=widget_type_repository
    )
    widget_service = providers.Factory(
        WidgetService, widget_repository=widget_repository
    )
    dataset_service = providers.Factory(
        DatasetService, dataset_repository=dataset_repository
    )
