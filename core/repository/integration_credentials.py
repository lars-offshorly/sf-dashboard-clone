from core.models.integration_credentials import IntegrationCredentials
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class IntegrationCredentialsRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        super().__init__(session, IntegrationCredentials)
