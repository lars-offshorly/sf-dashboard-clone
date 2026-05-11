from typing import Dict

from fastapi import APIRouter, BackgroundTasks, Depends

from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.dataset import (
    DatasetRequestDto,
    DatesetForWidgetTemplateRequestDto,
    FilterDatasetDto,
    FilterDatasetForWidgetTemplate,
    UpdateDatasetDto,
)
from core.dto.response.dataset import (
    DatasetForWidgetTemplateResponseDto,
    DatasetResponseDto,
)
from core.security.auth import is_authenticated
from core.security.permissions import (
    is_dataset_owner,
    is_widget_related_dataset_owner_or_member,
    is_related_widget_template_owner,
    is_widget_dataset_owner,
    is_edit_session_dataset_editor,
    is_widget_template_and_related_owner,
    is_widget_dataset_owner_or_dashboard_member,
    is_dashboard_dataset_owner_or_member,
    is_widget_template_dataset_owner_or_dataset_dashboard_owner_or_member_and_editor,
    is_edit_session_widget_dataset_editor,
)
from core.services.dataset import DatasetService, get_dataset_service

router = APIRouter(tags=["dataset"])


@router.get("/datasets/")
def get_datasets(
    filter_query: FilterDatasetDto = Depends(),
    service: DatasetService = Depends(get_dataset_service),
    is_owner_or_member: bool = Depends(is_widget_related_dataset_owner_or_member),
) -> PaginatedResponse[DatasetResponseDto]:  # type: ignore
    datasets = service.get_list(filter_query)
    return datasets


@router.post("/datasets/")
def create_dataset(
    dataset: DatasetRequestDto,
    background_tasks: BackgroundTasks,
    service: DatasetService = Depends(get_dataset_service),
    user: User = Depends(is_authenticated),
    is_owner_or_member=Depends(is_widget_dataset_owner_or_dashboard_member),
    is_editor=Depends(is_edit_session_widget_dataset_editor),
) -> DatasetResponseDto:
    dataset.created_by = user.id
    return service.create_dataset(dataset, background_tasks)


@router.get("/datasets/{pk}/")
def get_dataset(
    pk: int,
    service: DatasetService = Depends(get_dataset_service),
    is_owner_or_member: bool = Depends(is_dashboard_dataset_owner_or_member),
) -> DatasetResponseDto:
    return service.get_by_id(pk)


@router.patch("/datasets/{pk}/")
def update_dataset(
    pk: int,
    dataset: UpdateDatasetDto,
    background_tasks: BackgroundTasks,
    service: DatasetService = Depends(get_dataset_service),
    user: User = Depends(is_authenticated),
    is_owner_or_member: bool = Depends(is_dashboard_dataset_owner_or_member),
    is_editor=Depends(is_edit_session_dataset_editor),
) -> DatasetResponseDto:
    dataset.updated_by = user.id
    return service.update_dataset(pk, dataset, background_tasks)


@router.delete("/datasets/{pk}/")
def delete_dataset(
    pk: int,
    background_tasks: BackgroundTasks,
    service: DatasetService = Depends(get_dataset_service),
    is_owner_or_editor: bool = Depends(
        is_widget_template_dataset_owner_or_dataset_dashboard_owner_or_member_and_editor
    ),
    user: User = Depends(is_authenticated),
) -> Dict[str, str]:
    service.delete_dataset(pk, background_tasks, user.id)
    return {"message": "Successfully deleted!"}


@router.get("/widget-template/datasets/")
def get_datasets_for_widget_template(
    filter_query: FilterDatasetForWidgetTemplate = Depends(),
    service: DatasetService = Depends(get_dataset_service),
    is_owner: bool = Depends(is_related_widget_template_owner),
) -> PaginatedResponse[DatasetForWidgetTemplateResponseDto]:  # type: ignore
    datasets = service.get_list(filter_query)
    return datasets


@router.post("/widget-template/datasets/")
def create_dataset_for_widget_template(
    schema: DatesetForWidgetTemplateRequestDto,
    service: DatasetService = Depends(get_dataset_service),
    user: User = Depends(is_authenticated),
    is_widget_owner=Depends(is_widget_template_and_related_owner),
) -> DatasetForWidgetTemplateResponseDto:
    schema.created_by = user.id
    return service.add(schema)


@router.get("/widget-template/datasets/{pk}/")
def get_dataset_for_widget_template(
    pk: int,
    service: DatasetService = Depends(get_dataset_service),
    is_owner: bool = Depends(is_dataset_owner),
) -> DatasetForWidgetTemplateResponseDto:
    return service.get_by_id(pk)


@router.patch("/widget-template/datasets/{pk}/")
def update_dataset_for_widget_template(
    pk: int,
    dataset: UpdateDatasetDto,
    service: DatasetService = Depends(get_dataset_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_dataset_owner),
) -> DatasetForWidgetTemplateResponseDto:
    dataset.updated_by = user.id
    return service.patch(pk, dataset)
