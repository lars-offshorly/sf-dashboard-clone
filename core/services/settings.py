from fastapi import Depends

from core.models.commons.database import get_db
from core.repository.settings import SettingsRepository
from core.services import BaseService
from core.util.tenant_utils import TenantSession


class SettingsService(BaseService):
    pass


def get_settings_service(db: TenantSession = Depends(get_db)) -> SettingsService:
    return SettingsService(repository=SettingsRepository(db))
