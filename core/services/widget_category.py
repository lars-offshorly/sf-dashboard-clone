from fastapi import Depends

from core.models.commons.database import get_db
from core.repository.widget_category import WidgetCategoryRepository
from core.services.base_service import BaseService


class WidgetCategoryService(BaseService):
    def __init__(self, widget_category_repository: WidgetCategoryRepository):
        self.widget_category_repository = widget_category_repository
        super().__init__(widget_category_repository)


def get_widget_category_service(db=Depends(get_db)):
    widget_category_repository = WidgetCategoryRepository(db)
    return WidgetCategoryService(widget_category_repository)
