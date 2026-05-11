from core.models import WidgetInsight
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class WidgetInsightRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        super().__init__(session, WidgetInsight)
