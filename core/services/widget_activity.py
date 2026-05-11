from fastapi import Depends

from core.models.commons.database import get_db
from core.repository.widget_activity import WidgetActivityRepository
from core.services import BaseService
from core.util.tenant_utils import TenantSession


class WidgetActivityService(BaseService):
    def __init__(self, widget_activity_repository):
        self.widget_activity_repository = widget_activity_repository
        super().__init__(widget_activity_repository)


def get_widget_activity_service(
    db: TenantSession = Depends(get_db),
) -> WidgetActivityService:
    widget_activity_repository = WidgetActivityRepository(db)
    return WidgetActivityService(widget_activity_repository)
