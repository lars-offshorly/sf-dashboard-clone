from fastapi import Depends

from core.dto.request.parameter import UpdateParameterDto
from core.dto.request.widget_activity import WidgetActivityRequestDto
from core.exceptions import ValidationError
from core.models import Parameter
from core.models.commons.database import get_db
from core.models.widget_activity import WidgetActivityTypes
from core.repository import (
    WidgetRepository,
    DashboardUserRepository,
    DashboardRepository,
)
from core.repository.edit_session import EditSessionRepository
from core.repository.parameter import ParameterRepository
from core.repository.widget_activity import WidgetActivityRepository
from core.services.background_tasks.leaderboard import (
    handle_leaderboard_parameters_changed,
)
from core.services.base_service import BaseService
from core.util.utils import requires_patch


class ParameterService(BaseService):
    def __init__(
        self,
        parameter_repository: ParameterRepository,
        widget_repository: WidgetRepository,
        dashboard_user_repository: DashboardUserRepository,
        dashboard_repository: DashboardRepository,
        edit_session_repository: EditSessionRepository,
        widget_activity_repository: WidgetActivityRepository,
    ):
        self.parameter_repository = parameter_repository
        self.widget_repository = widget_repository
        self.dashboard_user_repository = dashboard_user_repository
        self.dashboard_repository = dashboard_repository
        self.edit_session_repository = edit_session_repository
        self.widget_activity_repository = widget_activity_repository
        super().__init__(parameter_repository)

    def create_parameter(self, schema, background_tasks):
        if (
            self.parameter_repository.filter_by_dict(
                {"widget_id": schema.widget_id}
            ).count()
            >= 20
        ):
            raise ValidationError(detail="A widget can have at most 4 parameters.")

        widget = self.widget_repository.read_by_id(schema.widget_id)
        if widget.is_leaderboard_root:
            background_tasks.add_task(
                handle_leaderboard_parameters_changed, self, widget.id
            )

        parameter = super().add(schema)
        self.widget_activity_repository.create(
            self.widget_activity_repository.create_parameter_activity_schema(
                parameter=parameter,
                actor_id=schema.created_by,
                activity_type=WidgetActivityTypes.parameter_added,
            )
        )
        return parameter

    def update_parameter(self, id_: int, schema, background_tasks):
        old_parameter = self.parameter_repository.read_by_id(id_, eager=True)
        old_parameter_dict = UpdateParameterDto.from_orm(old_parameter).dict()
        new_parameter_dict = schema.dict()
        if requires_patch(old_parameter_dict, new_parameter_dict):
            new_parameter: Parameter = self.patch(id_, schema)
            if old_parameter.widget.is_leaderboard_root:
                background_tasks.add_task(
                    handle_leaderboard_parameters_changed, self, old_parameter.widget.id
                )
            self.widget_activity_repository.create(
                self.widget_activity_repository.create_parameter_activity_schema(
                    parameter=new_parameter,
                    actor_id=schema.updated_by,
                    activity_type=WidgetActivityTypes.parameter_edited,
                )
            )
            return new_parameter
        return old_parameter

    def delete_parameter(self, id_, background_tasks, user_id):
        parameter = self.parameter_repository.read_by_id(id_, eager=True)

        widget = parameter.widget
        if widget.is_leaderboard_root:
            background_tasks.add_task(
                handle_leaderboard_parameters_changed, self, widget.id
            )

        self.widget_activity_repository.create(
            self.widget_activity_repository.create_parameter_activity_schema(
                parameter=parameter,
                actor_id=user_id,
                activity_type=WidgetActivityTypes.parameter_deleted,
            )
        )
        return self.remove_by_id(id_)

    def add_for_widget_template(self, schema):
        if (
            self.parameter_repository.filter_by_dict(
                {"widget_template_id": schema.widget_template_id}
            ).count()
            >= 20
        ):
            raise ValidationError(
                detail="A widget template can have at most 4 parameters."
            )

        return super().add(schema)


def get_parameter_service(db=Depends(get_db)):
    parameter_repository = ParameterRepository(db)
    widget_repository = WidgetRepository(db)
    dashboard_user_repository = DashboardUserRepository(db)
    dashboard_repository = DashboardRepository(db)
    edit_session_repository = EditSessionRepository(db)
    widget_activity_repository = WidgetActivityRepository(db)
    return ParameterService(
        parameter_repository=parameter_repository,
        widget_repository=widget_repository,
        dashboard_user_repository=dashboard_user_repository,
        dashboard_repository=dashboard_repository,
        edit_session_repository=edit_session_repository,
        widget_activity_repository=widget_activity_repository,
    )
