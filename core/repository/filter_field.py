from core.models import FilterField
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class FilterFieldRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, FilterField)
