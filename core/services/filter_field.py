from fastapi import Depends

from core.models.commons.database import get_db
from core.repository import FilterFieldRepository
from core.services.base_service import BaseService


class FilterFieldService(BaseService):
    def __init__(
        self,
        filter_field_repository: FilterFieldRepository,
    ):
        self.filter_field_repository = filter_field_repository
        super().__init__(filter_field_repository)


def get_filter_field_service(db=Depends(get_db)):
    filter_field_repository = FilterFieldRepository(db)
    return FilterFieldService(
        filter_field_repository=filter_field_repository,
    )
