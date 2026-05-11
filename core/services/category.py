from fastapi import Depends

from core.models.commons.database import get_db
from core.repository.category import CategoryRepository
from core.services.base_service import BaseService


class CategoryService(BaseService):
    def __init__(self, category_repository: CategoryRepository):
        self.category_repository = category_repository
        super().__init__(category_repository)


def get_category_service(db=Depends(get_db)):
    category_repository = CategoryRepository(db)
    return CategoryService(category_repository)
