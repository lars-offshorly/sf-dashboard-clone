from typing import List, Optional

from sqlalchemy.exc import IntegrityError

from core.common.enum import DashboardModules
from core.exceptions import DuplicatedError, ValidationError
from core.models import Dashboard, DashboardUser
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class DashboardUserRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, DashboardUser)

    # pylint: disable=duplicate-code
    def create(self, schema):
        query = self.model(**schema.dict())
        dashboard = self.session.query(Dashboard).get(schema.dashboard_id)
        if dashboard.module == DashboardModules.dashboards:
            max_position = self._get_max_position(
                schema.user_id, schema.folder_id, dashboard.module
            )
            query.position = max_position + 1
        else:
            max_module_position = self._get_max_position(
                schema.user_id, module=dashboard.module
            )
            query.module_position = max_module_position + 1
        if query.is_favorite:
            query.favorite_position = query.favorite_position = (
                self.filter_by_dict({"user_id": schema.user_id, "is_favorite": True})
                .join(Dashboard)
                .filter(
                    Dashboard.module == dashboard.module,
                )
                .count()
                + 1
            )
        try:
            self.session.add(query)
            self.session.commit()
            self.session.refresh(query)
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )
        return query

    def bulk_create(self, schema, batch_size=None):
        raise AttributeError("This method is not accessible in DashboardUserRepository")

    def update(self, id: int, schema, eager=False):
        try:
            dashboard_user = (
                self.session.query(self.model).filter(self.model.id == id).first()
            )
            if dashboard_user:
                old_folder_id = dashboard_user.folder_id
                favorite = dashboard_user.is_favorite
                super().update(id, schema)
                if schema.folder_id is not None and old_folder_id != schema.folder_id:
                    self._reassign_positions(dashboard_user.user_id, old_folder_id)
                    self._reassign_positions(dashboard_user.user_id, schema.folder_id)
                if (
                    schema.dict().get("is_favorite") is not None
                    and favorite != schema.is_favorite
                ):
                    self._reassign_favorite_positions(
                        dashboard_user.user_id, dashboard_user.dashboard.module
                    )
                    if not schema.is_favorite:
                        self.update_attr(id, "favorite_position", None)
            return self.read_by_id(id=id, eager=eager)
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )

    def update_attr(self, id: int, column: str, value):
        try:
            dashboard_user = super().update_attr(id, column, value)
            if column == "is_favorite":
                self._reassign_favorite_positions(
                    dashboard_user.user_id, dashboard_user.dashboard.module
                )
                if value is False:
                    super().update_attr(id, "favorite_position", None)
            return self.read_by_id(id)
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )

    def whole_update(self, id: int, schema):
        raise AttributeError("This method is not accessible in DashboardUserRepository")

    def delete_by_id(self, id: int):
        # See meth:bulk_delete
        raise AttributeError("This method is not accessible in DashboardUserRepository")

    def bulk_delete(self, ids: List[int], force: bool = False):
        if not ids:
            return
        dashboard_users = self.filter_by_dict({"id__in": ids})
        if dashboard_users.count() != len(ids):
            raise ValidationError(detail="Ids list contains wrong ids.")
        user_id = dashboard_users[0].user_id
        folders = set()
        modules = set()
        favorite_dashboard_modules = set()
        for dashboard_user in dashboard_users:
            folders.add(dashboard_user.folder_id)
            modules.add(dashboard_user.dashboard.module)
            if dashboard_user.is_favorite:
                favorite_dashboard_modules.add(dashboard_user.dashboard.module)
        if force:
            self.session.query(self.model).filter(self.model.id.in_(ids)).delete(
                synchronize_session=False
            )
        else:
            self.session.bulk_update_mappings(
                self.model,
                [
                    {
                        "id": id_,
                        "deleted": True,
                        "position": None,
                        "module_position": None,
                        "favorite_position": None,
                    }
                    for id_ in ids
                ],
            )
        self.session.commit()

        for folder_id in folders:
            self._reassign_positions(user_id, folder_id)

        for module in modules:
            self._reassign_module_positions(user_id, module)

        for module in favorite_dashboard_modules:
            self._reassign_favorite_positions(user_id, module)

    def _get_max_position(
        self,
        user_id: int,
        folder_id: Optional[int] = None,
        module: DashboardModules = DashboardModules.dashboards,
    ) -> int:
        if module == DashboardModules.dashboards:
            if folder_id:
                return self.filter_by_dict(
                    {"user_id": user_id, "folder_id": folder_id}
                ).count()
            else:
                return (
                    self.filter_by_dict({"user_id": user_id})
                    .filter_by(folder_id=None)
                    .count()
                )
        else:
            return (
                self.filter_by_dict({"user_id": user_id})
                .join(Dashboard)
                .filter(Dashboard.module == module)
                .count()
            )

    def _reassign_positions(self, user_id: int, folder_id: Optional[int]) -> None:
        dashboard_users = (
            self.filter_by_dict({"user_id": user_id, "folder_id__eq": folder_id})
            .join(Dashboard)
            .filter(Dashboard.module == DashboardModules.dashboards)
            .order_by("position")
        )
        self.bulk_update(
            [
                {"id": dashboard_user.id, "position": new_position}
                for new_position, dashboard_user in enumerate(
                    dashboard_users.all(), start=1
                )
            ]
        )

    def _reassign_module_positions(self, user_id: int, module) -> None:
        dashboard_users = (
            self.filter_by_dict({"user_id": user_id})
            .join(Dashboard)
            .filter(Dashboard.module == module)
            .order_by("module_position")
        )
        self.bulk_update(
            [
                {"id": dashboard_user.id, "module_position": new_module_position}
                for new_module_position, dashboard_user in enumerate(
                    dashboard_users.all(), start=1
                )
            ]
        )

    def _reassign_favorite_positions(self, user_id: int, module) -> None:
        dashboard_users = (
            self.filter_by_dict({"user_id": user_id, "is_favorite": True})
            .join(Dashboard)
            .filter(Dashboard.module == module)
            .order_by("favorite_position")
        )
        self.bulk_update(
            [
                {"id": dashboard_user.id, "favorite_position": new_favorite_position}
                for new_favorite_position, dashboard_user in enumerate(
                    dashboard_users.all(), start=1
                )
            ]
        )
