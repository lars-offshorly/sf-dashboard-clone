from typing import Dict

from fastapi import APIRouter, Depends

from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.category import (
    CategoryRequestDto,
    FilterCategoryDto,
    UpdateCategoryDto,
)
from core.dto.response.category import CategoryResponseDto
from core.security.auth import is_authenticated
from core.services.category import CategoryService, get_category_service

router = APIRouter(tags=["category"])


@router.get("/categories/")
def get_categories(
    filter_query: FilterCategoryDto = Depends(),
    service: CategoryService = Depends(get_category_service),
) -> PaginatedResponse[CategoryResponseDto]:  # type: ignore
    return service.get_list(filter_query)


@router.post("/categories/")
def create_category(
    category: CategoryRequestDto,
    service: CategoryService = Depends(get_category_service),
    user: User = Depends(is_authenticated),
) -> CategoryResponseDto:
    category.created_by = user.id
    return service.add(category)


@router.get("/categories/{pk}/")
def get_category(
    pk: int,
    service: CategoryService = Depends(get_category_service),
) -> CategoryResponseDto:
    return service.get_by_id(pk)


@router.patch("/categories/{pk}/")
def update_category(
    pk: int,
    category: UpdateCategoryDto,
    service: CategoryService = Depends(get_category_service),
    user: User = Depends(is_authenticated),
) -> CategoryResponseDto:
    category.updated_by = user.id
    return service.patch(pk, category)


@router.delete("/categories/{pk}/")
def delete_category(
    pk: int,
    service: CategoryService = Depends(get_category_service),
) -> Dict[str, str]:
    service.remove_by_id(pk)
    return {"message": "Successfully deleted!"}
