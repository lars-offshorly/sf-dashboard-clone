from core.models import AutoAccept
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class AutoAcceptRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, AutoAccept)
