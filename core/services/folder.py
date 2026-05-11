from typing import List

from fastapi import Depends

from core.exceptions import ValidationError
from core.models import Dashboard
from core.models.commons.database import get_db
from core.repository import DashboardRepository, DashboardUserRepository
from core.repository.folder import FolderRepository
from core.services.base_service import BaseService


class FolderService(BaseService):
    def __init__(
        self,
        folder_repository: FolderRepository,
        dashboard_repository: DashboardRepository,
        dashboard_user_repository: DashboardUserRepository,
    ):
        self.folder_repository = folder_repository
        self.dashboard_repository = dashboard_repository
        self.dashboard_user_repository = dashboard_user_repository
        super().__init__(folder_repository)

    def bulk_delete_folders(self, ids: List[int], user):
        folders = self.folder_repository.filter_by_dict(
            {"id__in": ids, "created_by": user.id}
        )
        if folders.count() != len(ids):
            raise ValidationError(detail="Array contains wrong values.")
        dashboard_users = self.dashboard_user_repository.filter_by_dict(
            {"folder_id__in": ids}
        )
        dashboards = {
            dashboard_user.dashboard_id
            for dashboard_user in dashboard_users.join(Dashboard)
            .filter(Dashboard.created_by == user.id)
            .all()
        }
        self.dashboard_user_repository.bulk_delete(
            ids=[dashboard_user.id for dashboard_user in dashboard_users.all()]
        )
        self.dashboard_repository.bulk_delete(ids=list(dashboards))
        self.folder_repository.bulk_delete(ids=ids)
        self._reassign_positions(user.id)

    def add(self, schema):
        self._ensure_name_unique(schema.created_by, schema.name)
        schema.position = self._get_max_position(schema.created_by) + 1
        return self._repository.create(schema)

    def patch(self, id_: int, schema):
        if schema.name is not None:
            self._ensure_name_unique(schema.updated_by, schema.name, exclude_id=id_)

        if schema.position is not None:
            max_position = self._get_max_position(schema.created_by)
            if schema.position > max_position:
                raise ValidationError(detail="Invalid position value")
            current_folder = self.get_by_id(id_)
            if current_folder.position > schema.position:
                folders = self.filter_by_dict(
                    {
                        "created_by": schema.created_by,
                        "position__gte": schema.position,
                        "position__lt": current_folder.position,
                    }
                )
                self._repository.bulk_update(
                    [
                        {"id": folder.id, "position": folder.position + 1}
                        for folder in folders
                    ]
                )
            elif current_folder.position < schema.position:
                folders = self.filter_by_dict(
                    {
                        "created_by": schema.created_by,
                        "position__lte": schema.position,
                        "position__gt": current_folder.position,
                    }
                )
                self._repository.bulk_update(
                    [
                        {"id": folder.id, "position": folder.position - 1}
                        for folder in folders
                    ]
                )
        return self._repository.update(id_, schema)

    def _get_max_position(self, created_by: int) -> int:
        return self.filter_by_dict({"created_by": created_by}).count()

    def _reassign_positions(self, created_by: int) -> None:
        folders = self.filter_by_dict({"created_by": created_by}).order_by("position")
        self.folder_repository.bulk_update(
            [
                {"id": folder.id, "position": new_position}
                for new_position, folder in enumerate(folders.all(), start=1)
            ]
        )


def get_folder_service(db=Depends(get_db)):
    dashboard_repository = DashboardRepository(db)
    dashboard_user_repository = DashboardUserRepository(db)
    folder_repository = FolderRepository(db)
    return FolderService(
        folder_repository=folder_repository,
        dashboard_repository=dashboard_repository,
        dashboard_user_repository=dashboard_user_repository,
    )
