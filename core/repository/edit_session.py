from core.repository.base_repository import BaseRepository
from core.models import EditSession
from core.util.tenant_utils import TenantSession


class EditSessionRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        super().__init__(session, EditSession)
