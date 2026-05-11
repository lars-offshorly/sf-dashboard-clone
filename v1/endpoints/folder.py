from typing import Dict

from fastapi import APIRouter, Depends

from core.dto.base.dto import BulkDeleteDto
from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.folder import FilterFolderDto, FolderRequestDto, UpdateFolderDto
from core.dto.response.folder import FolderResponseDto
from core.security.auth import is_authenticated
from core.security.permissions import is_folder_owner
from core.services.folder import FolderService, get_folder_service

router = APIRouter(tags=["folder"])


@router.get("/folders/")
def get_folders(
    filter_query: FilterFolderDto = Depends(),
    service: FolderService = Depends(get_folder_service),
    user: User = Depends(is_authenticated),
) -> PaginatedResponse[FolderResponseDto]:  # type: ignore
    filter_query.user_id = user.id
    return service.get_list(filter_query)


@router.post("/folders/")
def create_folder(
    folder: FolderRequestDto,
    service: FolderService = Depends(get_folder_service),
    user: User = Depends(is_authenticated),
) -> FolderResponseDto:
    folder.created_by = user.id
    return service.add(folder)


@router.get("/folders/{pk}/")
def get_folder(
    pk: int,
    service: FolderService = Depends(get_folder_service),
    is_owner: bool = Depends(is_folder_owner),
) -> FolderResponseDto:
    return service.get_by_id(pk)


@router.patch("/folders/{pk}/")
def update_folder(
    pk: int,
    folder: UpdateFolderDto,
    service: FolderService = Depends(get_folder_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_folder_owner),
) -> FolderResponseDto:
    folder.updated_by = user.id
    return service.patch(pk, folder)


@router.delete("/folders/{pk}/")
def delete_folder(
    pk: int,
    service: FolderService = Depends(get_folder_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_folder_owner),
) -> Dict[str, str]:
    service.bulk_delete_folders([pk], user)
    return {"message": "Successfully deleted!"}


@router.delete("/folders/")
def delete_folders(
    folders: BulkDeleteDto,
    service: FolderService = Depends(get_folder_service),
    user: User = Depends(is_authenticated),
) -> Dict[str, str]:
    service.bulk_delete_folders(folders.ids, user)
    return {"message": "Folders successfully deleted!"}
