from core.models.settings import Settings
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class SettingsRepository(BaseRepository):
    def __init__(self, db: TenantSession):
        super().__init__(db, Settings)
