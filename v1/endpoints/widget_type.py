from typing import Dict

from fastapi import APIRouter, Depends

from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.widget_type import (
    FilterWidgetTypeDto,
    UpdateWidgetTypeDto,
    WidgetTypeRequestDto,
)
from core.dto.response.widget_type import WidgetTypeResponseDto
from core.security.auth import is_authenticated
from core.services.widget_type import WidgetTypeService, get_widget_type_service

router = APIRouter(tags=["widget_type"])


@router.get("/widget_types/")
def get_widget_types(
    filter_query: FilterWidgetTypeDto = Depends(),
    service: WidgetTypeService = Depends(get_widget_type_service),
) -> PaginatedResponse[WidgetTypeResponseDto]:  # type: ignore
    return service.get_list(filter_query)


@router.post("/widget_types/")
def create_widget_type(
    widget_type: WidgetTypeRequestDto,
    service: WidgetTypeService = Depends(get_widget_type_service),
    user: User = Depends(is_authenticated),
) -> WidgetTypeResponseDto:
    widget_type.created_by = user.id
    return service.add(widget_type)


@router.get("/widget_types/{pk}/")
def get_widget_type(
    pk: int,
    service: WidgetTypeService = Depends(get_widget_type_service),
) -> WidgetTypeResponseDto:
    return service.get_by_id(pk)


@router.patch("/widget_types/{pk}/")
def update_widget_type(
    pk: int,
    widget_type: UpdateWidgetTypeDto,
    service: WidgetTypeService = Depends(get_widget_type_service),
    user: User = Depends(is_authenticated),
) -> WidgetTypeResponseDto:
    widget_type.updated_by = user.id
    return service.patch(pk, widget_type)


@router.delete("/widget_types/{pk}/")
def delete_widget_type(
    pk: int,
    service: WidgetTypeService = Depends(get_widget_type_service),
) -> Dict[str, str]:
    service.remove_by_id(pk)
    return {"message": "Successfully deleted!"}
