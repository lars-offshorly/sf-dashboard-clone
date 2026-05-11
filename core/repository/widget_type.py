from core.models import WidgetType
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class WidgetTypeRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, WidgetType)
