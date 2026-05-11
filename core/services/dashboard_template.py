from fastapi import Depends

from core.models.commons.database import get_db
from core.repository.dashboard_template import DashboardTemplateRepository
from core.services.base_service import BaseService


class DashboardTemplateService(BaseService):
    def __init__(self, dashboard_template_repository: DashboardTemplateRepository):
        self.dashboard_template_repository = dashboard_template_repository
        super().__init__(dashboard_template_repository)


def get_dashboard_template_service(db=Depends(get_db)):
    dashboard_template_repository = DashboardTemplateRepository(db)
    return DashboardTemplateService(
        dashboard_template_repository=dashboard_template_repository,
    )
