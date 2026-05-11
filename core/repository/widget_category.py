from core.models import WidgetCategory
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class WidgetCategoryRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, WidgetCategory)
