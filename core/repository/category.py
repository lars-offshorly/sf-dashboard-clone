from core.models import Category
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class CategoryRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, Category)
