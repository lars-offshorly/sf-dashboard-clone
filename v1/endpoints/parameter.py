from typing import Dict

from fastapi import APIRouter, Depends
from starlette.background import BackgroundTasks

from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.parameter import (
    FilterParameterDto,
    FilterParameterForWidgetTemplateDto,
    ParameterForWidgetTemplateRequestDto,
    ParameterRequestDto,
    UpdateParameterDto,
)
from core.dto.response.parameter import (
    ParameterForWidgetTemplateResponseDto,
    ParameterResponseDto,
)
from core.security.auth import is_authenticated
from core.security.permissions import (
    is_parameter_owner,
    is_parameters_owner,
    is_parameters_widget_template_owner,
    is_widget_parameter_owner,
    is_widget_template_and_parameter_owner,
    is_widget_parameter_owner_or_dashboard_member,
    is_edit_session_parameter_editor,
    is_dashboard_parameter_owner_or_member,
    is_widget_template_parameter_owner_or_parameter_dashboard_owner_or_member_and_editor,
    is_edit_session_widget_parameter_editor,
    is_widget_related_parameter_owner_or_member,
)
from core.services.parameter import ParameterService, get_parameter_service

router = APIRouter(tags=["parameter"])


@router.get("/parameters/")
def get_parameters(
    filter_query: FilterParameterDto = Depends(),
    service: ParameterService = Depends(get_parameter_service),
    is_owner_or_member: bool = Depends(is_widget_related_parameter_owner_or_member),
) -> PaginatedResponse[ParameterResponseDto]:  # type: ignore
    return service.get_list(filter_query)


@router.post("/parameters/")
def create_parameter(
    parameter: ParameterRequestDto,
    background_tasks: BackgroundTasks,
    service: ParameterService = Depends(get_parameter_service),
    user: User = Depends(is_authenticated),
    is_owner_or_member: bool = Depends(is_widget_parameter_owner_or_dashboard_member),
    is_editor: bool = Depends(is_edit_session_widget_parameter_editor),
) -> ParameterResponseDto:
    parameter.created_by = user.id
    return service.create_parameter(parameter, background_tasks)


@router.get("/parameters/{pk}/")
def get_parameter(
    pk: int,
    service: ParameterService = Depends(get_parameter_service),
    is_owner_or_member: bool = Depends(is_dashboard_parameter_owner_or_member),
) -> ParameterResponseDto:
    return service.get_by_id(pk)


@router.patch("/parameters/{pk}/")
def update_parameter(
    pk: int,
    parameter: UpdateParameterDto,
    background_tasks: BackgroundTasks,
    service: ParameterService = Depends(get_parameter_service),
    user: User = Depends(is_authenticated),
    is_owner_or_member: bool = Depends(is_dashboard_parameter_owner_or_member),
    is_editor: bool = Depends(is_edit_session_parameter_editor),
) -> ParameterResponseDto:
    parameter.updated_by = user.id
    return service.update_parameter(pk, parameter, background_tasks)


@router.delete("/parameters/{pk}/")
def delete_parameter(
    pk: int,
    background_tasks: BackgroundTasks,
    service: ParameterService = Depends(get_parameter_service),
    is_owner_or_editor: bool = Depends(
        is_widget_template_parameter_owner_or_parameter_dashboard_owner_or_member_and_editor
    ),
    user: User = Depends(is_authenticated),
) -> Dict[str, str]:
    service.delete_parameter(pk, background_tasks, user.id)
    return {"message": "Successfully deleted!"}


@router.get("/widget-template/parameters/")
def get_parameters_for_widget_template(
    filter_query: FilterParameterForWidgetTemplateDto = Depends(),
    service: ParameterService = Depends(get_parameter_service),
    is_owner: bool = Depends(is_parameters_widget_template_owner),
) -> PaginatedResponse[ParameterForWidgetTemplateResponseDto]:  # type: ignore
    parameters = service.get_list(filter_query)
    return parameters


@router.post("/widget-template/parameters/")
def create_parameter_for_widget_template(
    parameter: ParameterForWidgetTemplateRequestDto,
    service: ParameterService = Depends(get_parameter_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_widget_template_and_parameter_owner),
) -> ParameterForWidgetTemplateResponseDto:
    parameter.created_by = user.id
    return service.add_for_widget_template(parameter)


@router.get("/widget-template/parameters/{pk}/")
def get_parameter_for_widget_template(
    pk: int,
    service: ParameterService = Depends(get_parameter_service),
    is_owner: bool = Depends(is_parameter_owner),
) -> ParameterForWidgetTemplateResponseDto:
    return service.get_by_id(pk)


@router.patch("/widget-template/parameters/{pk}/")
def update_parameter_for_widget_template(
    pk: int,
    parameter: UpdateParameterDto,
    service: ParameterService = Depends(get_parameter_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_parameter_owner),
) -> ParameterForWidgetTemplateResponseDto:
    parameter.updated_by = user.id
    return service.patch(pk, parameter)
