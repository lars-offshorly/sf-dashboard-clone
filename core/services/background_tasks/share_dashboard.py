from typing import Optional

from core.dto.request.auto_accept import AutoAcceptDto
from core.dto.request.dashboard import ShareDashboardDto
from core.dto.request.dashboard_activity import DashboardActivityRequestDto
from core.dto.request.dashboard_user import DashboardUserRequestDto
from core.exceptions import ValidationError
from core.models.dashboard_activity import DashboardActivityTypes
from core.models.dashboard_user import DashboardTypes, SharedDashboardStatuses
from core.util.sns_messages import (
    get_dashboard_shared_sns_message,
    get_dashboard_unshared_sns_message,
)
from core.util.utils import publish_to_sns_topic


def publish_dashboard_shared_to_sns(
    dashboard_id: int,
    shared_to: list[dict],
    shared_by: Optional[int] = None,
    name: Optional[str] = None,
) -> None:
    messages = []
    for user in shared_to:
        dashboard_data_for_message = {
            "dashboard_id": dashboard_id,
            "shared_by": shared_by,
            "name": name,
            "user_id": user["user_id"],
            "status": user["status"].value,
        }
        messages.append(get_dashboard_shared_sns_message(dashboard_data_for_message))
    publish_to_sns_topic(messages)


def publish_dashboard_unshared_to_sns(
    dashboard_id: int,
    shared_to: list[int],
    shared_by: Optional[int] = None,
    name: Optional[str] = None,
) -> None:
    messages = []
    for user_id in shared_to:
        dashboard_data_for_message = {
            "dashboard_id": dashboard_id,
            "shared_by": shared_by,
            "name": name,
            "user_id": user_id,
        }
        messages.append(get_dashboard_unshared_sns_message(dashboard_data_for_message))
    publish_to_sns_topic(messages)


def share(
    service,
    id_: int,
    schema: ShareDashboardDto,
    user_id: int,
):
    dashboard = service.get_by_id(id_=id_, user_id=user_id)
    # create dashboard_user instances
    users_schema = []
    users = [shared_user.user_id for shared_user in schema.shared_to]
    if service.dashboard_user_repository.filter_by_dict(
        {
            "user_id__in": users,
            "dashboard_id": id_,
            "status_in": [
                SharedDashboardStatuses.PENDING,
                SharedDashboardStatuses.ACCEPTED,
            ],
        }
    ).count():
        raise ValidationError(detail="Dashboard already shared to selected user(s)")
    auto_accepts = {
        user.user_id: user
        for user in service.auto_accept_repository.filter_by_dict(
            {"user_id__in": users}
        ).all()
    }
    auto_accept_schemas = []

    for shared_user in schema.shared_to:
        if not auto_accepts.get(shared_user.user_id):
            # a dashboard is sharing to shared_user.user_id for the first time.
            # Need to create AutoAccept instance(done) and send notification to user with checkboxes
            auto_accept_schemas.append(
                AutoAcceptDto(  # type: ignore
                    user_id=shared_user.user_id,
                    auto_accept_all=False,
                    accept_from=[],
                    created_by=shared_user.user_id,
                    updated_by=None,
                ).dict()
            )
            user_schema = DashboardUserRequestDto(
                dashboard_id=dashboard.id,
                user_id=shared_user.user_id,
                shared_by=dashboard.created_by,
                role=shared_user.role,
                is_default=False,
                is_favorite=False,
                status=SharedDashboardStatuses.PENDING,
                type=DashboardTypes.SHARED_TO_ME,  # type: ignore
            )
        elif (
            auto_accepts[shared_user.user_id].auto_accept_all
            or user_id in auto_accepts[shared_user.user_id].accept_from
        ):
            # shared_user already set auto_accept from all user or from this user(user_id)
            # Need to send notification about shared dashboard without checkboxes
            user_schema = DashboardUserRequestDto(
                dashboard_id=dashboard.id,
                user_id=shared_user.user_id,
                shared_by=dashboard.created_by,
                role=shared_user.role,
                is_default=False,
                is_favorite=False,
                status=SharedDashboardStatuses.ACCEPTED,
                type=DashboardTypes.SHARED_TO_ME,  # type:ignore
            )
        else:
            # Shared user didn't set auto_accept=True nor added user_id to accept_from list.
            # Need to send notification with checkbox
            user_schema = DashboardUserRequestDto(
                dashboard_id=dashboard.id,
                user_id=shared_user.user_id,
                shared_by=dashboard.created_by,
                role=shared_user.role,
                is_default=False,
                is_favorite=False,
                status=SharedDashboardStatuses.PENDING,
                type=DashboardTypes.SHARED_TO_ME,  # type: ignore
            )
        service.dashboard_user_repository.create(user_schema)
        users_schema.append(user_schema.dict())

    service.auto_accept_repository.bulk_create(auto_accept_schemas)

    service.dashboard_activity_repository.create(
        DashboardActivityRequestDto(
            dashboard_id=dashboard.id,
            actor_id=user_id,
            activity_type=DashboardActivityTypes.dashboard_was_shared,
            details={"userIds": users},
        )
    )
    # publish events
    publish_dashboard_shared_to_sns(
        dashboard_id=dashboard.id,
        shared_to=users_schema,
        shared_by=user_id,
        name=dashboard.name,
    )


def stop_sharing(service, dashboard_id: int, shared_to: list[int], shared_by: int):
    dashboard = service.get_by_id(dashboard_id)
    publish_dashboard_unshared_to_sns(
        dashboard_id=dashboard_id,
        shared_to=shared_to,
        shared_by=shared_by,
        name=dashboard.name,
    )
