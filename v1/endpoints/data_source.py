from typing import Dict

from fastapi import APIRouter, Depends

from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.data_source import (
    DataSourceRequestDto,
    FilterDataSourceDto,
    UpdateDataSourceDto,
)
from core.dto.response.data_source import DataSourceResponseDto
from core.security.auth import is_authenticated
from core.services.data_source import DataSourceService, get_data_source_service

router = APIRouter(tags=["data_source"])


@router.get("/data-sources/")
def get_data_sources(
    filter_query: FilterDataSourceDto = Depends(),
    service: DataSourceService = Depends(get_data_source_service),
) -> PaginatedResponse[DataSourceResponseDto]:  # type: ignore
    return service.get_list(filter_query)


@router.post("/data-sources/")
def create_data_source(
    data_source: DataSourceRequestDto,
    service: DataSourceService = Depends(get_data_source_service),
    user: User = Depends(is_authenticated),
) -> DataSourceResponseDto:
    data_source.created_by = user.id
    return service.add(data_source)


@router.get("/data-sources/{pk}/")
def get_data_source(
    pk: int,
    service: DataSourceService = Depends(get_data_source_service),
) -> DataSourceResponseDto:
    return service.get_by_id(pk)


@router.patch("/data-sources/{pk}/")
def update_data_source(
    pk: int,
    data_source: UpdateDataSourceDto,
    service: DataSourceService = Depends(get_data_source_service),
    user: User = Depends(is_authenticated),
) -> DataSourceResponseDto:
    data_source.updated_by = user.id
    return service.patch(pk, data_source)


@router.delete("/data-sources/{pk}/")
def delete_data_source(
    pk: int,
    service: DataSourceService = Depends(get_data_source_service),
) -> Dict[str, str]:
    service.remove_by_id(pk)
    return {"message": "Successfully deleted!"}
