from typing import List, Optional

from fastapi import Depends, BackgroundTasks
from sqlalchemy.orm import Session

from core.common.enum import DashboardModules, DashboardTemplateUID, RelationTypes
from core.conf import current_tenant_schema
from core.dto.common.user import User
from core.dto.request.dashboard import (
    CreateDashboardDto,
    DashboardRequestDto,
    FilterDashboardDto,
    ShareDashboardDto,
    UpdateDashboardDto,
    BindIntegrationCredentialsDto,
)
from core.dto.request.dashboard_activity import (
    FilterDashboardActivity,
    DashboardActivityRequestDto,
)
from core.dto.request.dashboard_template import DashboardTemplateRequestDto
from core.dto.request.dashboard_user import (
    DashboardUserDto,
    DashboardUserRequestDto,
    FilterDashboardUserDto,
)
from core.exceptions import PermissionDenied, ValidationError
from core.listener.serializers.projects import (
    ProjectActivitySerializer,
    ProjectSerializer,
)
from core.models import Dashboard
from core.models.commons.database import get_db
from core.models.dashboard_activity import DashboardActivityTypes
from core.models.dashboard_user import (
    DashboardTypes,
    SharedDashboardRoles,
    SharedDashboardStatuses,
)
from core.repository import (
    AutoAcceptRepository,
    CategoryRepository,
    DashboardRepository,
    DashboardTemplateRepository,
    DashboardUserRepository,
    DatasetRepository,
    FolderRepository,
    FormulaRepository,
    ParameterRepository,
    WidgetRepository,
    WidgetSettingsRepository,
    WidgetTemplateRepository,
)
from core.repository.dashboard_activity import DashboardActivityRepository
from core.repository.edit_session import EditSessionRepository
from core.repository.integration_credentials import IntegrationCredentialsRepository
from core.repository.widget_activity import WidgetActivityRepository
from core.services.background_tasks.copy_dashboard_template_to_dashboard import (
    use_dashboard_templates,
)
from core.services.background_tasks.share_dashboard import (
    share,
    stop_sharing,
)
from core.services.base_service import BaseService
from core.util.send_email import send_share_dashboard_emails
from core.util.tenant_utils import get_cached_organization, TenantSession


class DashboardService(BaseService):  # pylint: disable=too-many-instance-attributes
    def __init__(  # pylint: disable=too-many-arguments
        self,
        dashboard_repository: DashboardRepository,
        dashboard_user_repository: DashboardUserRepository,
        folder_repository: FolderRepository,
        widget_repository: WidgetRepository,
        auto_accept_repository: AutoAcceptRepository,
        widget_settings_repository: WidgetSettingsRepository,
        dataset_repository: DatasetRepository,
        parameter_repository: ParameterRepository,
        formula_repository: FormulaRepository,
        dashboard_template_repository: DashboardTemplateRepository,
        widget_template_repository: WidgetTemplateRepository,
        category_repository: CategoryRepository,
        integration_credentials_repository: IntegrationCredentialsRepository,
        edit_session_repository: EditSessionRepository,
        dashboard_activity_repository: DashboardActivityRepository,
        widget_activity_repository: WidgetActivityRepository,
        session: TenantSession,
    ):
        self.dashboard_repository = dashboard_repository
        self.dashboard_user_repository = dashboard_user_repository
        self.folder_repository = folder_repository
        self.widget_repository = widget_repository
        self.auto_accept_repository = auto_accept_repository
        self.widget_settings_repository = widget_settings_repository
        self.dataset_repository = dataset_repository
        self.parameter_repository = parameter_repository
        self.formula_repository = formula_repository
        self.dashboard_template_repository = dashboard_template_repository
        self.widget_template_repository = widget_template_repository
        self.category_repository = category_repository
        self.integration_credentials_repository = integration_credentials_repository
        self.edit_session_repository = edit_session_repository
        self.dashboard_activity_repository = dashboard_activity_repository
        self.widget_activity_repository = widget_activity_repository
        self.session = session
        super().__init__(dashboard_repository)

    def get_by_id(self, id_: int, user_id: Optional[int] = None):
        return self.dashboard_repository.read_by_id(id_=id_, user_id=user_id)

    def add_with_user(self, schema, user_permissions):
        if schema.module != DashboardModules.dashboards and schema.is_default is True:
            raise ValidationError(
                detail=f"You cannot create default dashboard for {schema.module.value}."
            )

        self._ensure_name_unique(schema.created_by, schema.name)

        if schema.is_default is True:
            schema.relation_type = RelationTypes.module
            schema.relation_id = None
            default_dashboards = self.dashboard_repository.filter(
                FilterDashboardDto(
                    module=DashboardModules.dashboards,
                    is_default=True,
                    user_id=schema.created_by,
                    type_=None,
                ),
                user_permissions=user_permissions,
            )
            if default_dashboards.first():
                self.dashboard_user_repository.update_attr(
                    default_dashboards.first().dashboard_users[0].id,
                    "is_default",
                    False,
                )
        dashboard = self._repository.create(CreateDashboardDto.parse_obj(schema.dict()))
        user_schema = DashboardUserRequestDto(
            dashboard_id=dashboard.id,
            user_id=dashboard.created_by,
            shared_by=dashboard.created_by,
            role=SharedDashboardRoles.OWNER.value,
            type=DashboardTypes.PERSONAL.value,
            status=SharedDashboardStatuses.ACCEPTED.value,
            created_by=dashboard.created_by,
            updated_by=dashboard.updated_by,
            folder_id=schema.folder_id,
            is_default=schema.is_default,
            is_favorite=schema.is_favorite,
            auto_update=schema.auto_update,
        )
        self.dashboard_user_repository.create(user_schema)
        return self.get_by_id(dashboard.id, dashboard.created_by)

    def bind_integration_credentials(
        self, dashboard_id, schema: BindIntegrationCredentialsDto
    ):
        integration_credentials = self.integration_credentials_repository.read_by_id(
            schema.integration_credentials_id
        )
        dashboard = self.dashboard_repository.read_by_id(dashboard_id)
        if integration_credentials.created_by != dashboard.created_by:
            raise PermissionDenied

        return self.dashboard_repository.update_attr(
            dashboard_id, "integration_credentials_id", integration_credentials.id
        )

    def update_dashboard_user(
        self, dashboard_id, update_dashboard_schema: UpdateDashboardDto, user_id
    ):
        update_user_schema = DashboardUserDto.parse_obj(update_dashboard_schema)
        if update_user_schema.is_default is True:
            dashboard_user = self.dashboard_user_repository.filter_by_dict(
                {"user_id": user_id, "dashboard_id": dashboard_id}
            ).first()
            if dashboard_user.dashboard.module != DashboardModules.dashboards:
                raise ValidationError(detail="Dashboard cannot be default dashboard.")
            else:
                dashboard_users = (
                    self.dashboard_user_repository.filter_by_dict(
                        {"user_id": user_id, "is_default": True}
                    )
                    .join(Dashboard)
                    .filter(Dashboard.module == DashboardModules.dashboards)
                )
                if dashboard_users.count():
                    self.dashboard_user_repository.update_attr(
                        dashboard_users.first().id, "is_default", False
                    )
                update_user_schema.is_favorite = True

        if update_user_schema.dict() != {}:
            dashboard_user = self.get_dashboard_user(dashboard_id, user_id)
            self.dashboard_user_repository.update(dashboard_user.id, update_user_schema)

    def update(self, id_, schema, user_id):
        if schema.name is not None:
            self._ensure_name_unique(user_id, schema.name, id_)

        self.update_dashboard_user(id_, schema, user_id)
        if schema.is_default is True:
            schema.relation_type = RelationTypes.module
        schema.is_default = None
        schema.is_favorite = None
        schema.auto_update = None
        dashboard = self.patch(id_, schema, user_id)

        if schema.name is not None:
            activity = self.dashboard_activity_repository.create_dashboard_name_was_changed_activity_schema(
                dashboard
            )
            self.dashboard_activity_repository.create(activity)
        return dashboard

    def patch(self, id_: int, schema, user_id: Optional[int] = None):
        return self._repository.update(id_, schema, user_id)

    def share(
        self, id_: int, schema: ShareDashboardDto, user_id: int, background_tasks
    ):
        users = [shared_user.user_id for shared_user in schema.shared_to]
        if self.dashboard_user_repository.filter_by_dict(
            {
                "user_id__in": users,
                "dashboard_id": id_,
                "status_in": [
                    SharedDashboardStatuses.PENDING,
                    SharedDashboardStatuses.ACCEPTED,
                ],
            }
        ).all():
            raise ValidationError(detail="Dashboard already shared to selected user(s)")
        background_tasks.add_task(share, self, id_, schema, user_id)
        organization = get_cached_organization(
            self.session, schema_name=current_tenant_schema.get()
        )
        background_tasks.add_task(send_share_dashboard_emails, users, organization)
        # change first dashboard user's type_ from personal to shared_by_me
        dashboard_user = self.dashboard_user_repository.filter_by_dict(
            {
                "user_id": user_id,
                "dashboard_id": id_,
                "type_": DashboardTypes.PERSONAL,
            }
        ).first()

        if dashboard_user:
            self.dashboard_user_repository.update_attr(
                dashboard_user.id, "type_", DashboardTypes.SHARED_BY_ME
            )
        return self.get_by_id(id_=id_, user_id=user_id)

    def copy(self, id_, user: User, for_duplicating=False):
        dashboard = self.get_by_id(id_)
        dashboard_user = self.get_dashboard_user(
            dashboard_id=dashboard.id, user_id=user.id
        )
        schema = DashboardRequestDto.from_orm(dashboard)
        schema.name = (
            f"Duplicate of {schema.name}" if for_duplicating else f"{schema.name} Copy"
        )
        schema.created_by = user.id
        schema.updated_by = None
        schema.folder_id = dashboard_user.folder_id
        schema.is_default = False
        schema.is_favorite = False
        return self.add_with_user(schema, user_permissions=user.role_permissions)

    def delete_dashboards(self, ids: List[int], user: User):
        dashboard_users = self.dashboard_user_repository.filter_by_dict(
            {"dashboard_id__in": ids, "user_id": user.id}
        )
        if dashboard_users.count() != len(ids):
            raise ValidationError(detail="Array contains wrong values.")
        dash_users: List[int] = []
        dashboards: List[int] = []
        for dashboard_user in dashboard_users.all():
            if (
                dashboard_user.dashboard.module != DashboardModules.dashboards
                and dashboard_user.is_default is True
            ):
                raise ValidationError(
                    detail=f"You cannot delete {dashboard_user.dashboard.module.value} default dashboard."
                )
            if dashboard_user.role == SharedDashboardRoles.OWNER:
                dash_users.extend(
                    dash_user.id
                    for dash_user in self.dashboard_user_repository.filter_by_dict(
                        {"dashboard_id": dashboard_user.dashboard_id}
                    )
                )
                dashboards.append(dashboard_user.dashboard_id)
            else:
                dash_users.append(dashboard_user.id)
        if dashboards:
            self.dashboard_repository.bulk_delete(dashboards)
        self.dashboard_user_repository.bulk_delete(dash_users)
        # todo add background task to check dashboard_user type
        for dashboard_id in list(set(ids) - set(dashboards)):
            self._check_dashboard_type(dashboard_id)

    def accept_or_decline(self, id_, schema, user_id):
        if schema.status in [
            SharedDashboardStatuses.ACCEPTED,
            SharedDashboardStatuses.DECLINED,
        ]:
            dashboard_user = self.dashboard_user_repository.filter(
                FilterDashboardUserDto(dashboard_id=id_, user_id=user_id)
            )
            if dashboard_user.count() != 1:
                raise PermissionDenied
            self.dashboard_user_repository.update_attr(
                dashboard_user.first().id, "status", schema.status
            )
            return self.get_by_id(id_, user_id=user_id)
        else:
            raise ValidationError(detail="Unsupported status given.")

    def stop_sharing(self, id_: int, user_id: int, background_tasks: BackgroundTasks):
        dashboard_users = self.dashboard_user_repository.filter_by_dict(
            {
                "role__in": [
                    SharedDashboardRoles.MEMBER,
                    SharedDashboardRoles.VIEWER,
                    SharedDashboardRoles.GUEST,
                ],
                "dashboard_id": id_,
            }
        ).all()
        shared_to = [user.user_id for user in dashboard_users]
        background_tasks.add_task(stop_sharing, self, id_, shared_to, user_id)

        self.dashboard_user_repository.bulk_delete(
            ids=[user.id for user in dashboard_users]
        )
        self.dashboard_activity_repository.create(
            DashboardActivityRequestDto(
                actor_id=user_id,
                activity_type=DashboardActivityTypes.dashboard_was_unshared,
                dashboard_id=id_,
                details={"userIds": shared_to},
            )
        )

        owner = self.dashboard_user_repository.filter_by_dict(
            {"dashboard_id": id_, "role": SharedDashboardRoles.OWNER}
        ).first()
        self.dashboard_user_repository.update_attr(
            owner.id, "type_", DashboardTypes.PERSONAL
        )

    def get_dashboard_users(self, id_, schema):
        schema.dashboard_id = id_
        return self.dashboard_user_repository.list(schema)

    def get_dashboard_activities(self, id_: int, schema: FilterDashboardActivity):
        schema.dashboard_id = id_
        return self.dashboard_activity_repository.list(schema)

    def get_dashboard_user(self, dashboard_id, user_id):
        return self.dashboard_user_repository.filter_by_dict(
            {"dashboard_id": dashboard_id, "user_id": user_id}
        ).first()

    def change_dashboard_user_role(self, id_, schema):
        if schema.role == SharedDashboardRoles.OWNER:
            raise PermissionDenied
        return self.dashboard_user_repository.update_attr(
            self.get_dashboard_user(id_, schema.user_id).id, "role", schema.role
        )

    def delete_dashboard_users(self, id_, users: List[int], user):
        dashboard_users = self.dashboard_user_repository.filter_by_dict(
            {"dashboard_id": id_, "user_id__in": users}
        )
        if dashboard_users.count() != len(users):
            raise ValidationError(detail="Array contains wrong values.")
        self.dashboard_user_repository.bulk_delete(
            [user.id for user in dashboard_users.all()]
        )
        self._check_dashboard_type(id_)

    def _check_dashboard_type(self, dashboard_id):
        dashboard_users = self.dashboard_user_repository.filter_by_dict(
            {"dashboard_id": dashboard_id}
        )
        if dashboard_users.count() == 1:
            self.dashboard_user_repository.update_attr(
                dashboard_users.first().id, "type_", DashboardTypes.PERSONAL
            )

    def make_dashboard_template(self, dashboard_id, schema, user_id):
        dashboard = self.dashboard_repository.read_by_id(dashboard_id)
        return self.dashboard_template_repository.create(
            DashboardTemplateRequestDto(
                name=dashboard.name,
                color=dashboard.color,
                created_by=user_id,
                category_id=schema.category_id,
                module=dashboard.module,
            )
        )

    def use_dashboard_template(self, pk, user_id, module=None):
        dashboard_template = self.dashboard_template_repository.read_by_id(pk)
        dashboard = self.dashboard_repository.create(
            CreateDashboardDto(
                created_by=user_id,
                name=dashboard_template.name,
                color=dashboard_template.color,
                module=module if module else dashboard_template.module,
                dashboard_template_id=dashboard_template.id,
                integration=dashboard_template.integration,
            )
        )
        dashboard_user = self.dashboard_user_repository.create(
            DashboardUserRequestDto(
                user_id=user_id,
                shared_by=user_id,
                created_by=user_id,
                dashboard_id=dashboard.id,
                type_=DashboardTypes.PERSONAL,
                role=SharedDashboardRoles.OWNER,
                status=SharedDashboardStatuses.ACCEPTED,
            )
        )
        return dashboard

    def get_list(self, schema, eager=False, user_permissions=None):
        return self._repository.list(schema, eager, user_permissions=user_permissions)

    def handle_project_created(self, schema: ProjectSerializer):
        """
        If the Project Dashboard is exists then update fields.
        If not then create it and Dashboard User as an owner.
        """
        dashboard_template = self._get_dashboard_template(
            DashboardTemplateUID.PROJECTS_PROJECT
        )
        dashboard_name = f"{schema.name} Dashboard" if schema.name else None
        dashboard, created = self._get_or_create_dashboard(
            relation_id=schema.id,
            relation_type=RelationTypes.project,
            dashboard_template=dashboard_template,
            created_by=schema.belongs_to,
            name=dashboard_name,
        )
        self._create_or_update_dashboard_user(
            SharedDashboardRoles.OWNER,
            DashboardTypes.PERSONAL,
            dashboard,
            schema.belongs_to,
        )
        if created:
            use_dashboard_templates(schema.belongs_to, self, dashboard)
        for user_id in schema.assigned_to:  # type: ignore
            dashboard, created = self._get_or_create_dashboard(
                schema.id, RelationTypes.project, dashboard_template, user_id
            )
            self._create_or_update_dashboard_user(
                SharedDashboardRoles.OWNER,
                DashboardTypes.PERSONAL,
                dashboard,
                user_id,
            )
            if created:
                use_dashboard_templates(user_id, self, dashboard)  # type: ignore

    def handle_project_activity(self, schema: ProjectActivitySerializer):
        if schema.activity_type == "projectDeleted":
            self._handle_project_deleted_activity(schema)
        if schema.activity_type == "projectUpdated":
            self._handle_project_updated_activity(schema)

    def _handle_project_updated_activity(self, schema: ProjectActivitySerializer):
        if schema.details.get("field") == "assignments":
            # delete dashboards for removed users
            removed_users = set(schema.details.get("oldValue", [])) - set(
                schema.details.get("newValue", [])
            )
            dashboards_to_delete = self.dashboard_repository.filter_by_dict(
                {
                    "relation_id": schema.project_id,
                    "relation_type": RelationTypes.project,
                    "created_by__in": removed_users,
                }
            ).all()
            self._delete_dashboards_with_configs(
                [dashboard.id for dashboard in dashboards_to_delete]
            )
            # create dashboards for newly added users
            dashboard_template = self._get_dashboard_template(
                DashboardTemplateUID.PROJECTS_PROJECT
            )
            added_users = set(schema.details.get("newValue", [])) - set(
                schema.details.get("oldValue", [])
            )
            for user_id in added_users:
                dashboard, created = self._get_or_create_dashboard(
                    schema.project_id,
                    RelationTypes.project,
                    dashboard_template,
                    user_id,
                )
                self._create_or_update_dashboard_user(
                    SharedDashboardRoles.OWNER,
                    DashboardTypes.PERSONAL,
                    dashboard,
                    user_id,
                )
                if created:
                    use_dashboard_templates(user_id, self, dashboard)

    def _handle_project_deleted_activity(self, schema):
        dashboards = self.dashboard_repository.filter_by_dict(
            {
                "relation_id": schema.project_id,
                "relation_type:": RelationTypes.project,
            }
        ).all()
        self._delete_dashboards_with_configs([dashboard.id for dashboard in dashboards])

    def handle_queue_created(self, schema):
        dashboard_template = self._get_dashboard_template(
            DashboardTemplateUID.TICKETS_QUEUE
        )
        dashboard_name = f"{schema.name} Dashboard" if schema.name else None
        for member in schema.participants:
            dashboard, created = self._get_or_create_dashboard(
                relation_id=schema.queue_id,
                relation_type=RelationTypes.queue,
                dashboard_template=dashboard_template,
                created_by=member.user_id,
                name=dashboard_name,
            )
            self._create_or_update_dashboard_user(
                role=SharedDashboardRoles.OWNER,
                type_=DashboardTypes.PERSONAL,
                dashboard=dashboard,
                user_id=member.user_id,
                external_data=member.role.value,
            )
            if created:
                use_dashboard_templates(member.user_id, self, dashboard)

    def handle_queue_member_changed(self, schema):
        dashboard_template = self._get_dashboard_template(
            DashboardTemplateUID.TICKETS_QUEUE
        )

        old_members = schema.members.get("old", [])
        new_members = schema.members.get("new", [])

        if old_members:
            user_ids = [member.user_id for member in old_members]
            role_map = {member.user_id: member.role.value for member in old_members}
            dashboard_users = (
                self.dashboard_user_repository.filter_by_dict({"user_id__in": user_ids})
                .join(Dashboard)
                .filter(
                    Dashboard.dashboard_template_id == dashboard_template.id,
                    Dashboard.created_by.in_(user_ids),
                    Dashboard.deleted.is_(False),
                    Dashboard.relation_id == str(schema.queue_id),
                    Dashboard.relation_type == RelationTypes.queue,
                )
                .all()
            )
            dashboards_to_delete = []
            dashboard_users_to_update = []
            for dashboard_user in dashboard_users:
                role_to_remove = role_map.get(dashboard_user.user_id)
                if role_to_remove and role_to_remove in dashboard_user.external_data:
                    if len(dashboard_user.external_data) > 1:
                        dashboard_user.external_data.remove(role_to_remove)
                        dashboard_users_to_update.append(
                            {
                                "id": dashboard_user.id,
                                "external_data": dashboard_user.external_data,
                            }
                        )
                    elif len(dashboard_user.external_data) == 1:
                        dashboards_to_delete.append(dashboard_user.dashboard_id)
            self.dashboard_user_repository.bulk_update(dashboard_users_to_update)
            self._delete_dashboards_with_configs(dashboards_to_delete)

        for member in new_members:
            dashboard, created = self._get_or_create_dashboard(
                relation_id=schema.queue_id,
                relation_type=RelationTypes.queue,
                dashboard_template=dashboard_template,
                created_by=member.user_id,
            )
            self._create_or_update_dashboard_user(
                role=SharedDashboardRoles.OWNER,
                type_=DashboardTypes.PERSONAL,
                dashboard=dashboard,
                user_id=member.user_id,
                external_data=member.role.value,
            )
            if created:
                use_dashboard_templates(member.user_id, self, dashboard)

    def _delete_dashboards_with_configs(self, dashboard_ids: List[int]):
        self.dashboard_user_repository.filter_by_dict(
            {"dashboard_id__in": dashboard_ids}
        ).delete()
        widgets = self.widget_repository.filter_by_dict(
            {"dashboard_id__in": dashboard_ids}
        ).all()
        widget_ids = [widget.id for widget in widgets]
        self.dataset_repository.filter_by_dict({"widget_id__in": widget_ids}).delete()
        self.parameter_repository.filter_by_dict({"widget_id__in": widget_ids}).delete()
        self.formula_repository.filter_by_dict({"widget_id__in": widget_ids}).delete()
        self.widget_settings_repository.filter_by_dict(
            {"widget_id__in": widget_ids}
        ).delete()
        self.widget_repository.bulk_delete(widget_ids, force=True)
        self.dashboard_repository.bulk_delete(dashboard_ids, force=True)

    def _get_dashboard_template(self, dashboard_template_uid):
        return self.dashboard_template_repository.filter_by_dict(
            {"uid": dashboard_template_uid}
        ).first()

    def _get_or_create_dashboard(
        self,
        relation_id,
        relation_type,
        dashboard_template,
        created_by,
        name: Optional[str] = None,
    ):
        dashboard = self.filter_by_dict(
            {
                "relation_id": str(relation_id),
                "relation_type:": relation_type,
                "dashboard_template_id": dashboard_template.id,
                "created_by": created_by,
            }
        ).first()
        created = False

        if not dashboard:
            dashboard = self.add(
                CreateDashboardDto(
                    relation_id=str(relation_id),
                    name=name or dashboard_template.name,
                    color=dashboard_template.color,
                    module=dashboard_template.module,
                    relation_type=relation_type,
                    created_by=created_by,
                    dashboard_template_id=dashboard_template.id,
                    integration=dashboard_template.integration,
                )
            )
            created = True

        return dashboard, created

    def _create_or_update_dashboard_user(
        self, role, type_, dashboard, user_id, external_data=None
    ):
        dashboard_user = self.get_dashboard_user(dashboard.id, user_id)
        schema = DashboardUserRequestDto(
            role=role,
            user_id=user_id,
            is_default=True,
            is_favorite=True,
            created_by=user_id,
            dashboard_id=dashboard.id,
            shared_by=dashboard.created_by,
            type_=type_,
            status=SharedDashboardStatuses.ACCEPTED,
        )
        if dashboard_user:
            if dashboard_user.external_data:
                if external_data in dashboard_user.external_data:
                    schema.external_data = dashboard_user.external_data
                else:
                    schema.external_data = dashboard_user.external_data + [
                        external_data
                    ]
            else:
                schema.external_data = [external_data]
            self.dashboard_user_repository.update(dashboard_user.id, schema)
        else:
            schema.external_data = [external_data]
            self.dashboard_user_repository.create(schema)

    def handle_queue_was_deleted(self, schema):
        dashboards = self.filter_by_dict(
            {
                "relation_id": str(schema.queue_id),
                "relation_type:": RelationTypes.queue,
            }
        )
        self._delete_dashboards_with_configs([dashboard.id for dashboard in dashboards])


def get_dashboard_service(db=Depends(get_db)):
    dashboard_repository = DashboardRepository(db)
    dashboard_user_repository = DashboardUserRepository(db)
    folder_repository = FolderRepository(db)
    widget_repository = WidgetRepository(db)
    auto_accept_repository = AutoAcceptRepository(db)
    widget_settings_repository = WidgetSettingsRepository(db)
    dataset_repository = DatasetRepository(db)
    parameter_repository = ParameterRepository(db)
    formula_repository = FormulaRepository(db)
    dashboard_template_repository = DashboardTemplateRepository(db)
    widget_template_repository = WidgetTemplateRepository(db)
    category_repository = CategoryRepository(db)
    integration_credentials_repository = IntegrationCredentialsRepository(db)
    edit_session_repository = EditSessionRepository(db)
    dashboard_activity_repository = DashboardActivityRepository(db)
    widget_activity_repository = WidgetActivityRepository(db)
    return DashboardService(
        dashboard_repository=dashboard_repository,
        dashboard_user_repository=dashboard_user_repository,
        folder_repository=folder_repository,
        widget_repository=widget_repository,
        auto_accept_repository=auto_accept_repository,
        widget_settings_repository=widget_settings_repository,
        dataset_repository=dataset_repository,
        parameter_repository=parameter_repository,
        formula_repository=formula_repository,
        dashboard_template_repository=dashboard_template_repository,
        widget_template_repository=widget_template_repository,
        category_repository=category_repository,
        integration_credentials_repository=integration_credentials_repository,
        edit_session_repository=edit_session_repository,
        dashboard_activity_repository=dashboard_activity_repository,
        widget_activity_repository=widget_activity_repository,
        session=db,
    )
