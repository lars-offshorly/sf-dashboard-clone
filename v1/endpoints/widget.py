from typing import Dict, List

from core.common.enum import WidgetTypeIds
from core.dto.request.leaderboard_result import FilterLeaderboardResultDto
from core.dto.request.widget_activity import FilterWidgetActivityDto
from core.dto.response.bonus_points import BonusPointsResponseDto
from core.dto.response.leaderboard_result import LeaderboardResultResponseDto
from core.dto.response.widget_activity import WidgetActivityResponseDto
from core.dto.response.widget_insight import WidgetInsightResponseDto

from fastapi import APIRouter, BackgroundTasks, Depends

from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.widget import (
    ConvertToWidgetTemplateDto,
    FilterWidgetDto,
    RecentlyUsedWidgetsDto,
    SaveToLibrariesDto,
    UpdateWidgetDto,
    WidgetRequestDto,
    FilterLeaderboardWidgetsDto,
    WidgetsBulkCreateDto,
)
from core.dto.request.widget_insight import (
    WidgetInsightRequestDto,
    FilterWidgetInsightDto,
)
from core.dto.request.widget_settings import (
    DuplicatedWidgetCoordinatesDto,
    UpdateWidgetSettingsDto,
    DuplicatedLeaderboardWidgetDto,
)
from core.dto.response.widget import WidgetResponseDto, WidgetLayoutResponseDto
from core.dto.response.widget_template import WidgetTemplateResponseDto
from core.security.auth import is_authenticated
from core.security.permissions import (
    can_view_widget,
    can_view_widgets,
    is_widget_owner,
    is_leaderboard_widget_participant,
    is_widget_dashboard_owner_or_member,
    is_dashboard_widget_owner_or_member,
    is_edit_session_widget_editor,
    is_widget_template_owner_or_widget_dashboard_owner_or_member_and_editor,
    is_edit_session_widget_dashboard_editor,
    is_dashboard_owner_or_member,
)
from core.services.background_tasks.copy_widget_to_widget import copy_widget_to_widget
from core.services.background_tasks.copy_widget_to_widget_template import (
    copy_widget_to_widget_template,
)
from core.services.widget import WidgetService, get_widget_service
from core.services.widget_template import (
    WidgetTemplateService,
    get_widget_template_service,
)
from core.tasks import update_leaderboard

router = APIRouter(tags=["widget"])


@router.get("/widgets/")
def get_widgets(
    filter_query: FilterWidgetDto = Depends(),
    service: WidgetService = Depends(get_widget_service),
    user: User = Depends(is_authenticated),
    can_view: bool = Depends(can_view_widgets),
) -> PaginatedResponse[WidgetResponseDto]:  # type: ignore
    return service.get_list(filter_query, eager=True)


@router.get("/widgets/layouts/")
def get_widgets_layout(
    filter_query: FilterWidgetDto = Depends(),
    service: WidgetService = Depends(get_widget_service),
    user: User = Depends(is_authenticated),
    can_view: bool = Depends(can_view_widgets),
) -> List[WidgetLayoutResponseDto]:
    return service.get_widgets_layout(filter_query)


@router.post("/widgets/")
def create_widget(
    widget: WidgetRequestDto,
    background_tasks: BackgroundTasks,
    service: WidgetService = Depends(get_widget_service),
    user: User = Depends(is_authenticated),
    is_dashboard_owner_or_member: bool = Depends(is_widget_dashboard_owner_or_member),
    is_editor: bool = Depends(is_edit_session_widget_dashboard_editor),
) -> WidgetResponseDto:
    widget.created_by = user.id
    widget.widget_template_uid = None
    return service.create_widget(widget, background_tasks)


@router.post("/widgets/bulk-create/")
def bulk_create_widgets(
    widgets: WidgetsBulkCreateDto,
    user: User = Depends(is_authenticated),
    service: WidgetService = Depends(get_widget_service),
) -> List[WidgetResponseDto]:
    is_dashboard_owner_or_member(widgets.dashboard_id, user, service)
    return service.bulk_create_widgets(widgets, user)


@router.get("/widgets/{pk}/")
def get_widget(
    pk: int,
    service: WidgetService = Depends(get_widget_service),
    can_view_widget: bool = Depends(can_view_widget),
) -> WidgetResponseDto:
    return service.get_by_id(pk)


@router.patch("/widgets/{pk}/")
def update_widget(
    pk: int,
    widget: UpdateWidgetDto,
    service: WidgetService = Depends(get_widget_service),
    user: User = Depends(is_authenticated),
    is_owner_or_member=Depends(is_dashboard_widget_owner_or_member),
    is_editor=Depends(is_edit_session_widget_editor),
) -> WidgetResponseDto:
    UpdateWidgetDto.validate_repopulate_fields(widget.repopulate_fields)
    widget.updated_by = user.id
    return service.update_widget(pk, widget, user.id)


@router.delete("/widgets/{pk}/")
def delete_widget(
    pk: int,
    background_tasks: BackgroundTasks,
    service: WidgetService = Depends(get_widget_service),
    user: User = Depends(is_authenticated),
    is_owner_or_editor: bool = Depends(
        is_widget_template_owner_or_widget_dashboard_owner_or_member_and_editor
    ),
) -> Dict[str, str]:
    service.delete_widget(pk, background_tasks, user_id=user.id)
    return {"message": "Successfully deleted!"}


@router.patch("/widgets/{pk}/settings/")
def change_settings(
    pk: int,
    background_tasks: BackgroundTasks,
    schema: UpdateWidgetSettingsDto,
    service: WidgetService = Depends(get_widget_service),
    user: User = Depends(is_authenticated),
    is_owner_or_member=Depends(is_dashboard_widget_owner_or_member),
    is_editor=Depends(is_edit_session_widget_editor),
) -> WidgetResponseDto:
    return service.change_settings(pk, schema, background_tasks, user_id=user.id)


@router.get("/widgets/{pk}/insights/")
def get_widget_insights(
    pk: int,
    filter_query: FilterWidgetInsightDto = Depends(),
    service: WidgetService = Depends(get_widget_service),
    can_view_widget: bool = Depends(can_view_widget),
) -> PaginatedResponse[WidgetInsightResponseDto]:  # type: ignore
    filter_query.widget_id = pk
    return service.get_insights(filter_query)


@router.get("/widgets/{pk}/activities/")
def get_widget_activities(
    pk: int,
    filter_query: FilterWidgetActivityDto = Depends(),
    service: WidgetService = Depends(get_widget_service),
    can_view_widget: bool = Depends(can_view_widget),
) -> PaginatedResponse[WidgetActivityResponseDto]:  # type: ignore
    filter_query.widget_id = pk
    return service.get_list_widget_activity(filter_query)


@router.get("/leaderboard-widgets/")
def get_leaderboard_widgets(
    service: WidgetService = Depends(get_widget_service),
    filter_query: FilterLeaderboardWidgetsDto = Depends(),
    user: User = Depends(is_authenticated),
) -> PaginatedResponse[WidgetResponseDto]:  # type: ignore
    filter_query.type_id = WidgetTypeIds.LEADERBOARD
    return service.get_list_leaderboards(filter_query, user.id)


@router.post("/widgets/{pk}/insights/")
def create_widget_insight(
    pk: int,
    schema: WidgetInsightRequestDto,
    service: WidgetService = Depends(get_widget_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_dashboard_widget_owner_or_member),
    is_editor=Depends(is_edit_session_widget_editor),
) -> WidgetInsightResponseDto:
    schema.widget_id = pk
    schema.created_by = user.id
    return service.add_insight(schema)


@router.post("/widgets/{pk}/duplicate/")
def duplicate_widget(
    pk: int,
    schema: DuplicatedWidgetCoordinatesDto,
    background_tasks: BackgroundTasks,
    service: WidgetService = Depends(get_widget_service),
    user: User = Depends(is_authenticated),
    is_owner=Depends(is_widget_owner),
) -> WidgetResponseDto:
    new_widget = service.duplicate(
        pk, schema, user_id=user.id, background_tasks=background_tasks
    )
    background_tasks.add_task(
        copy_widget_to_widget, service, pk, new_widget.id, user.id
    )
    return new_widget


@router.post("/widgets/{pk}/duplicate-leaderboard-widget/")
def duplicate_leaderboard_widget(
    pk: int,
    schema: DuplicatedLeaderboardWidgetDto,
    background_tasks: BackgroundTasks,
    service: WidgetService = Depends(get_widget_service),
    is_leaderboard_participant: bool = Depends(is_leaderboard_widget_participant),
    user=Depends(is_authenticated),
) -> WidgetResponseDto:
    new_widget = service.duplicate_leaderboard_widget_to_widget(
        pk, schema.widget_id, user.id
    )
    background_tasks.add_task(
        copy_widget_to_widget, service, pk, new_widget.id, user.id
    )
    return new_widget


@router.get("/widgets/{pk}/leaderboard-bonus-points/")
def leaderboard_bonus_points(
    pk: int,
    service: WidgetService = Depends(get_widget_service),
    is_leaderboard_participant: bool = Depends(is_leaderboard_widget_participant),
) -> List[BonusPointsResponseDto]:
    return service.leaderboard_bonus_points(pk)


@router.get("/widgets/{pk}/leaderboard-results/")
def leaderboard_results(
    pk: int,
    filter_query: FilterLeaderboardResultDto = Depends(),
    service: WidgetService = Depends(get_widget_service),
    is_leaderboard_participant: bool = Depends(is_leaderboard_widget_participant),
) -> PaginatedResponse[LeaderboardResultResponseDto]:  # type: ignore
    filter_query.widget_id = pk
    return service.get_list_leaderboard_results(filter_query)


@router.post("/widgets/{pk}/update-leaderboard-results/")
def update_leaderboard_results(
    pk: int,
    is_owner_or_member: bool = Depends(is_dashboard_widget_owner_or_member),
    is_editor=Depends(is_edit_session_widget_editor),
) -> Dict[str, str]:
    task_id = update_leaderboard.delay(pk=pk, recalculate_bonus_points=False)
    return {"message": "Recalculating successfully started.", "task_id": str(task_id)}


@router.post("/widgets/{pk}/save-to-libraries/")
def save_to_libraries(
    pk: int,
    schema: SaveToLibrariesDto,
    background_tasks: BackgroundTasks,
    widget_template_service: WidgetTemplateService = Depends(
        get_widget_template_service
    ),
    user: User = Depends(is_authenticated),
    is_owner=Depends(is_widget_owner),
) -> WidgetTemplateResponseDto:
    widget_template = widget_template_service.save_to_libraries(pk, schema, user.id)
    background_tasks.add_task(
        copy_widget_to_widget_template,
        widget_template_service,
        pk,
        widget_template.id,
        user.id,
    )
    return widget_template


@router.get("/recently-used-widgets/")
def recently_used_widgets(
    schema: RecentlyUsedWidgetsDto = Depends(),
    service: WidgetService = Depends(get_widget_service),
    user: User = Depends(is_authenticated),
) -> PaginatedResponse[WidgetResponseDto]:  # type: ignore
    return service.recently_used_widgets(schema, user.id)


@router.post("/widgets/{pk}/convert-to-template/")
def convert_to_template(
    pk: int,
    schema: ConvertToWidgetTemplateDto,
    background_tasks: BackgroundTasks,
    widget_template_service: WidgetTemplateService = Depends(
        get_widget_template_service
    ),
    user: User = Depends(is_authenticated),
    is_owner=Depends(is_widget_owner),
) -> WidgetTemplateResponseDto:
    widget_template = widget_template_service.convert_to_widget_template(
        pk, schema, user.id
    )
    background_tasks.add_task(
        copy_widget_to_widget_template,
        widget_template_service,
        pk,
        widget_template.id,
        user.id,
    )
    return widget_template
