from fastapi import Depends

from core.models.commons.database import get_db
from core.services.base_service import BaseService
from core.repository.integration_credentials import IntegrationCredentialsRepository
from core.util.tenant_utils import TenantSession


class IntegrationCredentialsService(BaseService):
    def __init__(
        self,
        repository: IntegrationCredentialsRepository,
    ):
        self.integration_credentials_repository = repository
        super().__init__(repository)


def get_integration_credentials_service(
    db: TenantSession = Depends(get_db),
) -> IntegrationCredentialsService:
    repository = IntegrationCredentialsRepository(db)
    service = IntegrationCredentialsService(repository)
    return service
