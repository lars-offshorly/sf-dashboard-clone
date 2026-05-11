from fastapi import Depends
from sqlalchemy.orm import Session

from core.models.commons.database import get_db
from core.repository.dashboard_activity import DashboardActivityRepository
from core.services import BaseService


class DashboardActivityService(BaseService):
    def __init__(self, dashboard_activity_repository: DashboardActivityRepository):
        self.dashboard_activity_repository = dashboard_activity_repository
        super().__init__(dashboard_activity_repository)


def get_dashboard_activity_service(
    db: Session = Depends(get_db),
) -> DashboardActivityService:
    dashboard_activity_repository = DashboardActivityRepository(db)
    return DashboardActivityService(dashboard_activity_repository)
