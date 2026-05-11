from fastapi import Depends
from sqlalchemy.orm import Session

from core.common.enum import (
    DashboardModules,
    DashboardTemplateUID,
    PlacementDirections,
    RelationTypes,
    UserRoles,
)
from core.dto.request.dashboard import ChangePositionDto, CreateDashboardDto
from core.dto.request.dashboard_user import DashboardUserRequestDto
from core.exceptions import ValidationError
from core.models import Dashboard
from core.models.commons.database import get_db
from core.models.dashboard_user import (
    DashboardTypes,
    SharedDashboardRoles,
    SharedDashboardStatuses,
)
from core.repository import (
    DashboardRepository,
    DashboardTemplateRepository,
    FolderRepository,
)
from core.repository.dashboard_user import DashboardUserRepository
from core.repository.widget_template import WidgetTemplateRepository
from core.services.background_tasks.copy_dashboard_template_to_dashboard import (
    use_dashboard_templates,
)
from core.services.base_service import BaseService
from core.services.dashboard import get_dashboard_service


class DashboardUserService(BaseService):
    def __init__(
        self,
        dashboard_repository: DashboardRepository,
        dashboard_user_repository: DashboardUserRepository,
        dashboard_template_repository: DashboardTemplateRepository,
        folder_repository: FolderRepository,
        widget_template_repository: WidgetTemplateRepository,
        session: Session,
    ):
        self.dashboard_repository = dashboard_repository
        self.dashboard_user_repository = dashboard_user_repository
        self.dashboard_template_repository = dashboard_template_repository
        self.folder_repository = folder_repository
        self.widget_template_repository = widget_template_repository
        self.session = session
        super().__init__(dashboard_user_repository)

    def handle_user_created(self, schema):
        dashboard_template_uids = [
            DashboardTemplateUID.HR_HUB_PERSONAL,
            DashboardTemplateUID.HR_HUB_ATTENDANCE,
            DashboardTemplateUID.HR_HUB_LEAVES,
            DashboardTemplateUID.HR_HUB_PAYROLL,
            # DashboardTemplateUID.HR_HUB_HR_ADMIN,
            DashboardTemplateUID.PROJECTS_MODULE,
            DashboardTemplateUID.TICKETS_MODULE,
            DashboardTemplateUID.HOME,
        ]
        if schema.roles and {
            UserRoles.ADMIN.value,
            UserRoles.MANAGER.value,
            UserRoles.TIMEKEEPING_ADMIN.value,
            UserRoles.TIMEKEEPER.value,
        }.intersection(schema.roles):
            dashboard_template_uids.extend(
                [
                    DashboardTemplateUID.HR_HUB_ATTENDANCE_PERSONAL,
                    DashboardTemplateUID.HR_HUB_LEAVES_PERSONAL,
                ]
            )

        filtered_dashboard_templates = (
            self.dashboard_template_repository.filter_by_dict(
                {"uid__in": dashboard_template_uids}
            ).all()
        )

        for template in filtered_dashboard_templates:
            default_dashboard = (
                self.dashboard_repository.filter_by_default_user_dashboard(
                    template,
                    schema.user_id,
                )
            )

            dashboard_schema = CreateDashboardDto(
                name=template.name,
                color=template.color,
                dashboard_template_id=template.id,
                module=template.module,
                relation_type=RelationTypes.module,
                created_by=schema.user_id,
                integration=template.integration,
            )

            if not default_dashboard:
                dashboard = self.dashboard_repository.create(dashboard_schema)
                dashboard_user_schema = DashboardUserRequestDto(
                    user_id=schema.user_id,
                    dashboard_id=dashboard.id,
                    shared_by=schema.user_id,
                    role=SharedDashboardRoles.OWNER,
                    type_=DashboardTypes.PERSONAL,
                    status=SharedDashboardStatuses.ACCEPTED,
                    created_by=schema.user_id,
                    is_default=True,
                    is_favorite=True,
                )
                self.add(dashboard_user_schema)
                use_dashboard_templates(
                    schema.user_id, get_dashboard_service(self.session), dashboard
                )

    def change_position(self, id_, schema: ChangePositionDto, user_id):  # noqa
        if schema.module != DashboardModules.dashboards:
            schema.target_folder_id = None
            return self._change_module_position(id_, schema, user_id)

        current_dashboard_user = self.dashboard_user_repository.filter_by_dict(
            {
                "dashboard_id": id_,
                "user_id": user_id,
            }
        ).first()
        if current_dashboard_user.dashboard.module != DashboardModules.dashboards:
            raise ValidationError(detail="Wrong Dashboard ID provided.")
        current_folder_id = current_dashboard_user.folder_id
        new_position = current_dashboard_user.position

        if schema.target_dashboard_id in [0, -1]:
            self._move_to_top_or_bottom(
                current_dashboard_user=current_dashboard_user,
                target_dashboard_id=schema.target_dashboard_id,
                user_id=user_id,
                module=schema.module,
                current_folder_id=current_folder_id,
                target_folder_id=schema.target_folder_id,
            )
            return self.dashboard_repository.read_by_id(id_=id_, user_id=user_id)

        if schema.target_folder_id and schema.target_dashboard_id:
            # Moving dashboard from one folder to another.
            # In this case positions inside two folders should be reassigned.
            target_folder = self.folder_repository.filter_by_dict(
                {"created_by": user_id, "id": schema.target_folder_id}
            ).first()
            if not target_folder:
                raise ValidationError(detail="Wrong TargetFolderId provided.")

            target_dashboard_user = self.dashboard_user_repository.filter_by_dict(
                {
                    "dashboard_id": schema.target_dashboard_id,
                    "user_id": user_id,
                }
            ).first()
            if (
                not target_dashboard_user
                or target_dashboard_user.dashboard.module != DashboardModules.dashboards
            ):
                raise ValidationError(detail="Wrong targetDashboardId provided.")
            if target_dashboard_user.folder_id != schema.target_folder_id:
                raise ValidationError(
                    detail="Target dashboard does not belong to target folder."
                )
            new_position = self._get_new_position(
                current_dashboard_position=current_dashboard_user.position,
                target_dashboard_position=target_dashboard_user.position,
                placement_direction=schema.placement_direction,
                current_folder_id=current_folder_id,
                target_folder_id=target_folder.id,
            )
            self._assign_new_positions(
                current_dashboard_position=current_dashboard_user.position,
                new_position=new_position,
                user_id=user_id,
                current_folder_id=current_folder_id,
                target_folder_id=target_folder.id,
            )

            self.dashboard_user_repository.update_attr(
                current_dashboard_user.id, "folder_id", target_folder.id
            )

        elif schema.target_folder_id and not schema.target_dashboard_id:
            # Moving dashboard from one folder into another, but target folder has no dashboards
            # in this case current dashboard's position will be 1 in target folder.
            # current folder's dashboards' positions will be reassigned.
            target_folder = self.folder_repository.filter_by_dict(
                {"created_by": user_id, "id": schema.target_folder_id}
            ).first()
            if not target_folder:
                raise ValidationError(detail="Wrong TargetFolderId provided.")
            if self.dashboard_user_repository.filter_by_dict(
                {"user_id": user_id, "folder_id": schema.target_folder_id}
            ).count():
                raise ValidationError(detail="targetDashboardId is not provided.")

            dashboard_users = (
                self.dashboard_user_repository.filter_by_dict(
                    {
                        "user_id": user_id,
                        "position__gt": current_dashboard_user.position,
                        "folder_id__eq": current_folder_id,
                    }
                )
                .join(Dashboard)
                .filter(Dashboard.module == DashboardModules.dashboards)
            )
            self._update_positions(dashboard_users, increment=False)
            new_position = 1
            self.dashboard_user_repository.update_attr(
                current_dashboard_user.id, "folder_id", target_folder.id
            )

        elif not schema.target_folder_id and schema.target_dashboard_id:
            # Moving dashboard into No folder state.
            # in this case current dashboard's folder_id will be Null.
            # current folder's dashboards' positions will be reassigned.
            target_dashboard_user = self.dashboard_user_repository.filter_by_dict(
                {
                    "dashboard_id": schema.target_dashboard_id,
                    "user_id": user_id,
                }
            ).first()
            if (
                not target_dashboard_user
                or target_dashboard_user.dashboard.module != DashboardModules.dashboards
            ):
                raise ValidationError(detail="Wrong targetDashboardId provided.")
            if target_dashboard_user.folder_id is not None:
                raise ValidationError(
                    detail="Target dashboard is inside a folder, please provide targetFolderId."
                )
            new_position = self._get_new_position(
                current_dashboard_position=current_dashboard_user.position,
                target_dashboard_position=target_dashboard_user.position,
                placement_direction=schema.placement_direction,
                current_folder_id=current_folder_id,
                target_folder_id=schema.target_folder_id,
            )
            self._assign_new_positions(
                current_dashboard_position=current_dashboard_user.position,
                new_position=new_position,
                user_id=user_id,
                current_folder_id=current_folder_id,
                target_folder_id=schema.target_folder_id,
            )
            self.dashboard_user_repository.update_attr(
                current_dashboard_user.id, "folder_id", None
            )

        elif not schema.target_folder_id and not schema.target_dashboard_id:
            # Moving dashboard from one folder into "No folder", but "No folder" has no dashboards
            # in this case current dashboard's position will be 1 in No folder state.
            # current folder's dashboards' position will be reassigned.

            if self.dashboard_user_repository.filter_by_dict(
                {"user_id": user_id, "folder_id__isnull": True}
            ).count():
                raise ValidationError(
                    detail="There are dashboards in No folder. Please provide targetDashboardId."
                )

            dashboard_users = (
                self.dashboard_user_repository.filter_by_dict(
                    {
                        "user_id": user_id,
                        "position__gt": current_dashboard_user.position,
                        "folder_id__eq": current_folder_id,
                    }
                )
                .join(Dashboard)
                .filter(Dashboard.module == DashboardModules.dashboards)
            )
            self._update_positions(dashboard_users, increment=False)
            new_position = 1
            self.dashboard_user_repository.update_attr(
                current_dashboard_user.id, "folder_id", None
            )

        self.dashboard_user_repository.update_attr(
            current_dashboard_user.id, "position", new_position
        )
        return self.dashboard_repository.read_by_id(id_=id_, user_id=user_id)

    def _change_module_position(self, id_, schema, user_id):
        # Update dashboard position inside another module except Dashboards.
        # Used "module_position" field.
        current_dashboard_user = self.dashboard_user_repository.filter_by_dict(
            {
                "dashboard_id": id_,
                "user_id": user_id,
            }
        ).first()
        if current_dashboard_user.dashboard.module == DashboardModules.dashboards:
            raise ValidationError(detail="Dashboard does not belong to given module.")

        if schema.target_dashboard_id in [0, -1]:
            self._move_to_top_or_bottom(
                current_dashboard_user=current_dashboard_user,
                target_dashboard_id=schema.target_dashboard_id,
                user_id=user_id,
                module=schema.module,
            )
            return self.dashboard_repository.read_by_id(id_=id_, user_id=user_id)

        target_dashboard_user = self.dashboard_user_repository.filter_by_dict(
            {
                "dashboard_id": schema.target_dashboard_id,
                "user_id": user_id,
            }
        ).first()

        if not target_dashboard_user:
            raise ValidationError(detail="Wrong targetDashboardId provided.")
        if (
            target_dashboard_user.dashboard.module == DashboardModules.dashboards
            or target_dashboard_user.dashboard.module
            != current_dashboard_user.dashboard.module
        ):
            raise ValidationError(
                detail="Target dashboard does not belong to given module."
            )

        if (
            current_dashboard_user.module_position
            > target_dashboard_user.module_position
        ):
            new_module_position = (
                target_dashboard_user.module_position
                if schema.placement_direction == PlacementDirections.ABOVE
                else target_dashboard_user.module_position + 1
            )
            dashboard_users = (
                self.dashboard_user_repository.filter_by_dict(
                    {
                        "user_id": user_id,
                        "module_position__gte": new_module_position,
                        "module_position__lt": current_dashboard_user.module_position,
                    }
                )
                .join(Dashboard)
                .filter(Dashboard.module == schema.module)
            )

            self._update_module_positions(dashboard_users, increment=True)
        else:
            new_module_position = (
                target_dashboard_user.module_position - 1
                if schema.placement_direction == PlacementDirections.ABOVE
                else target_dashboard_user.module_position
            )
            dashboard_users = (
                self.dashboard_user_repository.filter_by_dict(
                    {
                        "user_id": user_id,
                        "module_position__lte": new_module_position,
                        "module_position__gt": current_dashboard_user.module_position,
                    }
                )
                .join(Dashboard)
                .filter(Dashboard.module == schema.module)
            )
            self._update_module_positions(dashboard_users, increment=False)
        self.dashboard_user_repository.update_attr(
            current_dashboard_user.id, "module_position", new_module_position
        )
        return self.dashboard_repository.read_by_id(id_=id_, user_id=user_id)

    def _assign_new_positions(
        self,
        current_dashboard_position,
        new_position,
        user_id,
        current_folder_id=None,
        target_folder_id=None,
    ):
        if target_folder_id == current_folder_id:
            if current_dashboard_position > new_position:
                dashboard_users = (
                    self.dashboard_user_repository.filter_by_dict(
                        {
                            "user_id": user_id,
                            "position__gte": new_position,
                            "position__lt": current_dashboard_position,
                            "folder_id__eq": current_folder_id,
                        }
                    )
                    .join(Dashboard)
                    .filter(Dashboard.module == DashboardModules.dashboards)
                )
                self._update_positions(dashboard_users, increment=True)
            else:
                dashboard_users = (
                    self.dashboard_user_repository.filter_by_dict(
                        {
                            "user_id": user_id,
                            "position__lte": new_position,
                            "position__gt": current_dashboard_position,
                            "folder_id__eq": current_folder_id,
                        }
                    )
                    .join(Dashboard)
                    .filter(Dashboard.module == DashboardModules.dashboards)
                )
                self._update_positions(dashboard_users, increment=False)
        else:
            dashboard_users = (
                self.dashboard_user_repository.filter_by_dict(
                    {
                        "user_id": user_id,
                        "position__gte": new_position,
                        "folder_id__eq": target_folder_id,
                    }
                )
                .join(Dashboard)
                .filter(Dashboard.module == DashboardModules.dashboards)
            )
            self._update_positions(dashboard_users, increment=True)
            dashboard_users = (
                self.dashboard_user_repository.filter_by_dict(
                    {
                        "user_id": user_id,
                        "position__gt": current_dashboard_position,
                        "folder_id__eq": current_folder_id,
                    }
                )
                .join(Dashboard)
                .filter(Dashboard.module == DashboardModules.dashboards)
            )
            self._update_positions(dashboard_users, increment=False)

    @staticmethod
    def _get_new_position(
        current_dashboard_position,
        target_dashboard_position,
        placement_direction=PlacementDirections.ABOVE,
        current_folder_id=None,
        target_folder_id=None,
    ) -> int:
        if target_folder_id == current_folder_id:
            if current_dashboard_position > target_dashboard_position:
                return (
                    target_dashboard_position
                    if placement_direction == PlacementDirections.ABOVE
                    else target_dashboard_position + 1
                )
            else:
                return (
                    target_dashboard_position - 1
                    if placement_direction == PlacementDirections.ABOVE
                    else target_dashboard_position
                )
        else:
            return (
                target_dashboard_position
                if placement_direction == PlacementDirections.ABOVE
                else target_dashboard_position + 1
            )

    def _update_positions(self, dashboard_users, increment=True):
        adjustment = 1 if increment else -1
        self.dashboard_user_repository.bulk_update(
            [
                {
                    "id": dashboard_user.id,
                    "position": dashboard_user.position + adjustment,
                }
                for dashboard_user in dashboard_users.all()
            ]
        )

    def _update_module_positions(self, dashboard_users, increment=True):
        adjustment = 1 if increment else -1
        self.dashboard_user_repository.bulk_update(
            [
                {
                    "id": dashboard_user.id,
                    "module_position": dashboard_user.module_position + adjustment,
                }
                for dashboard_user in dashboard_users.all()
            ]
        )

    def _move_to_top_or_bottom(
        self,
        current_dashboard_user,
        target_dashboard_id,
        user_id,
        module,
        current_folder_id=None,
        target_folder_id=None,
    ) -> None:
        if target_dashboard_id not in [-1, 0]:
            raise ValueError("target_dashboard_id should be '0' or '-1'.")
        if module == DashboardModules.dashboards:
            if target_dashboard_id == 0:
                # Moving dashboard from one folder to another as first element.
                # In this case positions inside two folders should be reassigned.
                new_position = 1
                if (
                    target_folder_id
                    and not self.folder_repository.filter_by_dict(
                        {"created_by": user_id, "id": target_folder_id}
                    ).first()
                ):
                    raise ValidationError(detail="Wrong TargetFolderId provided.")
                self._assign_new_positions(
                    current_dashboard_position=current_dashboard_user.position,
                    new_position=new_position,
                    user_id=user_id,
                    current_folder_id=current_folder_id,
                    target_folder_id=target_folder_id,
                )
            else:
                # Moving dashboard from one folder to another as last element.
                # In this case positions inside two folders should be reassigned.
                new_position = self.dashboard_user_repository.filter_by_dict(
                    {"user_id": user_id, "folder_id__eq": target_folder_id}
                ).count() + (1 if current_folder_id != target_folder_id else 0)
                self._assign_new_positions(
                    current_dashboard_position=current_dashboard_user.position,
                    new_position=new_position,
                    user_id=user_id,
                    current_folder_id=current_folder_id,
                    target_folder_id=target_folder_id,
                )
            self.dashboard_user_repository.update_attr(
                current_dashboard_user.id, "folder_id", target_folder_id
            )
            self.dashboard_user_repository.update_attr(
                current_dashboard_user.id, "position", new_position
            )
        else:
            if target_dashboard_id == 0:
                # Moving dashboard as first element in other modules except Dashboards.
                new_module_position = 1
                dashboard_users = (
                    self.dashboard_user_repository.filter_by_dict(
                        {
                            "user_id": user_id,
                            "module_position__gte": new_module_position,
                            "module_position__lt": current_dashboard_user.module_position,
                        }
                    )
                    .join(Dashboard)
                    .filter(Dashboard.module == module)
                )
                self._update_module_positions(dashboard_users, increment=True)
            else:
                new_module_position = (
                    self.dashboard_user_repository.filter_by_dict(
                        {
                            "user_id": user_id,
                        }
                    )
                    .join(Dashboard)
                    .filter(Dashboard.module == module)
                    .count()
                )
                dashboard_users = (
                    self.dashboard_user_repository.filter_by_dict(
                        {
                            "user_id": user_id,
                            "module_position__lte": new_module_position,
                            "module_position__gt": current_dashboard_user.module_position,
                        }
                    )
                    .join(Dashboard)
                    .filter(Dashboard.module == module)
                )
                self._update_module_positions(dashboard_users, increment=False)
            self.dashboard_user_repository.update_attr(
                current_dashboard_user.id, "module_position", new_module_position
            )


def get_dashboard_user_service(db=Depends(get_db)):
    dashboard_repository = DashboardRepository(db)
    dashboard_user_repository = DashboardUserRepository(db)
    dashboard_template_repository = DashboardTemplateRepository(db)
    widget_template_repository = WidgetTemplateRepository(db)
    folder_repository = FolderRepository(db)
    return DashboardUserService(
        dashboard_repository=dashboard_repository,
        dashboard_user_repository=dashboard_user_repository,
        dashboard_template_repository=dashboard_template_repository,
        widget_template_repository=widget_template_repository,
        folder_repository=folder_repository,
        session=db,
    )
