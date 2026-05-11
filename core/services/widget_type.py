from fastapi import Depends

from core.models.commons.database import get_db
from core.repository.widget_type import WidgetTypeRepository
from core.services.base_service import BaseService


class WidgetTypeService(BaseService):
    def __init__(self, widget_type_repository: WidgetTypeRepository):
        self.widget_type_repository = widget_type_repository
        super().__init__(widget_type_repository)


def get_widget_type_service(db=Depends(get_db)):
    widget_type_repository = WidgetTypeRepository(db)
    return WidgetTypeService(widget_type_repository=widget_type_repository)
