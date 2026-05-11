from fastapi import Depends

from core.models.commons.database import get_db
from core.repository.widget_settings import WidgetSettingsRepository
from core.services.base_service import BaseService


class WidgetSettingsService(BaseService):
    def __init__(self, widget_settings_repository: WidgetSettingsRepository):
        self.widget_settings_repository = widget_settings_repository
        super().__init__(widget_settings_repository)


def get_widget_settings_service(db=Depends(get_db)):
    widget_settings_repository = WidgetSettingsRepository(db)
    return WidgetSettingsService(widget_settings_repository=widget_settings_repository)
