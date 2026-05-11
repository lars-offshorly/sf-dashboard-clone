from core.models import WidgetTemplate
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class WidgetTemplateRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, WidgetTemplate)
