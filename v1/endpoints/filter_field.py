from typing import Dict

from fastapi import APIRouter, Depends

from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.filter_field import (
    FilterFieldDto,
    FilterFieldRequestDto,
    UpdateFilterFieldDto,
)
from core.dto.response.filter_field import FilterFieldResponseDto
from core.security.auth import is_authenticated
from core.services.filter_field import FilterFieldService, get_filter_field_service

router = APIRouter(tags=["filter_field"])


@router.get("/filter-fields/")
def get_filter_fields(
    filter_query: FilterFieldDto = Depends(),
    service: FilterFieldService = Depends(get_filter_field_service),
) -> PaginatedResponse[FilterFieldResponseDto]:  # type: ignore
    return service.get_list(filter_query)


@router.post("/filter-fields/")
def create_filter_field(
    filter_field: FilterFieldRequestDto,
    service: FilterFieldService = Depends(get_filter_field_service),
    user: User = Depends(is_authenticated),
) -> FilterFieldResponseDto:
    filter_field.created_by = user.id
    return service.add(filter_field)


@router.get("/filter-fields/{pk}/")
def get_filter_field(
    pk: int,
    service: FilterFieldService = Depends(get_filter_field_service),
) -> FilterFieldResponseDto:
    return service.get_by_id(pk)


@router.patch("/filter-fields/{pk}/")
def update_filter_field(
    pk: int,
    filter_field: UpdateFilterFieldDto,
    service: FilterFieldService = Depends(get_filter_field_service),
    user: User = Depends(is_authenticated),
) -> FilterFieldResponseDto:
    filter_field.updated_by = user.id
    return service.patch(pk, filter_field)


@router.delete("/filter-fields/{pk}/")
def delete_filter_field(
    pk: int,
    service: FilterFieldService = Depends(get_filter_field_service),
) -> Dict[str, str]:
    service.remove_by_id(pk)
    return {"message": "Successfully deleted!"}
