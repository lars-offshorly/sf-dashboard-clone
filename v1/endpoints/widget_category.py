from typing import Dict

from fastapi import APIRouter, Depends

from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.widget_category import (
    FilterWidgetCategoryDto,
    UpdateWidgetCategoryDto,
    WidgetCategoryRequestDto,
)
from core.dto.response.widget_category import WidgetCategoryResponseDto
from core.security.auth import is_authenticated
from core.services.widget_category import (
    WidgetCategoryService,
    get_widget_category_service,
)

router = APIRouter(tags=["widget_category"])


@router.get("/widget-categories/")
def get_widget_categories(
    filter_query: FilterWidgetCategoryDto = Depends(),
    service: WidgetCategoryService = Depends(get_widget_category_service),
) -> PaginatedResponse[WidgetCategoryResponseDto]:  # type: ignore
    return service.get_list(filter_query)


@router.post("/widget-categories/")
def create_widget_category(
    widget_category: WidgetCategoryRequestDto,
    service: WidgetCategoryService = Depends(get_widget_category_service),
    user: User = Depends(is_authenticated),
) -> WidgetCategoryResponseDto:
    widget_category.created_by = user.id
    return service.add(widget_category)


@router.get("/widget-categories/{pk}/")
def get_widget_category(
    pk: int,
    service: WidgetCategoryService = Depends(get_widget_category_service),
) -> WidgetCategoryResponseDto:
    return service.get_by_id(pk)


@router.patch("/widget-categories/{pk}/")
def update_widget_category(
    pk: int,
    widget_category: UpdateWidgetCategoryDto,
    service: WidgetCategoryService = Depends(get_widget_category_service),
    user: User = Depends(is_authenticated),
) -> WidgetCategoryResponseDto:
    widget_category.updated_by = user.id
    return service.patch(pk, widget_category)


@router.delete("/widget-categories/{pk}/")
def delete_widget_category(
    pk: int,
    service: WidgetCategoryService = Depends(get_widget_category_service),
) -> Dict[str, str]:
    service.remove_by_id(pk)
    return {"message": "Successfully deleted!"}
