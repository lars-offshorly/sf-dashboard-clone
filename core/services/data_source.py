from fastapi import Depends

from core.models.commons.database import get_db
from core.repository import DataSourceRepository
from core.services.base_service import BaseService


class DataSourceService(BaseService):
    def __init__(
        self,
        data_source_repository: DataSourceRepository,
    ):
        self.data_source_repository = data_source_repository
        super().__init__(data_source_repository)


def get_data_source_service(db=Depends(get_db)):
    data_source_repository = DataSourceRepository(db)
    return DataSourceService(
        data_source_repository=data_source_repository,
    )
