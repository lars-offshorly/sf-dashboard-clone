from core.exceptions import DuplicatedError
from core.models import WidgetSettings
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class WidgetSettingsRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, WidgetSettings)

    def create(self, schema):
        widget_id = getattr(schema, "widget_id", None)
        widget_template_id = getattr(schema, "widget_template_id", None)
        if widget_id and self.filter_by_dict({"widget_id": widget_id}).first():
            raise DuplicatedError(detail="Settings already exist for this widget")
        if (
            widget_template_id
            and self.filter_by_dict({"widget_template_id": widget_template_id}).first()
        ):
            raise DuplicatedError(
                detail="Settings already exist for this widget template"
            )
        return super().create(schema)
