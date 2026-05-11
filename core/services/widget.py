from datetime import datetime

from dateutil.relativedelta import relativedelta
from fastapi import Depends, BackgroundTasks
from sqlalchemy.orm import joinedload

from core.common.enum import WidgetFormulaTypes, WidgetTypeIds
from core.common.pagination import paginate
from core.dto.request.dataset import DatasetRequestDto
from core.dto.request.formula import FormulaRequestDto
from core.dto.request.parameter import ParameterRequestDto
from core.dto.request.widget import (
    WidgetRequestDto,
    UpdateWidgetDto,
    FilterWidgetDto,
)
from core.dto.request.widget_activity import (
    WidgetActivityRequestDto,
    FilterWidgetActivityDto,
)
from core.dto.request.widget_settings import (
    WidgetSettingsRequestDto,
    UpdateWidgetSettingsDto,
)
from core.exceptions import ValidationError
from core.models import Dashboard, Widget, WidgetSettings
from core.models.commons.database import get_db
from core.models.widget_activity import WidgetActivityTypes
from core.repository import (
    DashboardRepository,
    DatasetRepository,
    FormulaRepository,
    ParameterRepository,
    WidgetRepository,
    WidgetSettingsRepository,
    WidgetTemplateRepository,
    WidgetCategoryRepository,
    WidgetInsightRepository,
    DashboardUserRepository,
)
from core.repository.bonus_points import BonusPointsRepository
from core.repository.dashboard_activity import DashboardActivityRepository
from core.repository.edit_session import EditSessionRepository
from core.repository.leaderboard_result import LeaderboardResultRepository
from core.repository.widget_activity import WidgetActivityRepository
from core.services.background_tasks.leaderboard import (
    handle_leaderboard_participants_added,
    handle_leaderboard_participants_removed,
    handle_leaderboard_removed,
    handle_leaderboard_settings_updated,
)
from core.services.base_service import BaseService
from core.util.datetime import now
from core.util.utils import requires_patch


class WidgetService(BaseService):
    def __init__(
        self,
        widget_repository: WidgetRepository,
        dataset_repository: DatasetRepository,
        widget_settings_repository: WidgetSettingsRepository,
        parameter_repository: ParameterRepository,
        formula_repository: FormulaRepository,
        widget_category_repository: WidgetCategoryRepository,
        dashboard_repository: DashboardRepository,
        widget_template_repository: WidgetTemplateRepository,
        widget_insight_repository: WidgetInsightRepository,
        bonus_points_repository: BonusPointsRepository,
        leaderboard_result_repository: LeaderboardResultRepository,
        dashboard_user_repository: DashboardUserRepository,
        dashboard_activity_repository: DashboardActivityRepository,
        edit_session_repository: EditSessionRepository,
        widget_activity_repository: WidgetActivityRepository,
    ):
        self.widget_repository = widget_repository
        self.dataset_repository = dataset_repository
        self.widget_settings_repository = widget_settings_repository
        self.parameter_repository = parameter_repository
        self.formula_repository = formula_repository
        self.widget_category_repository = widget_category_repository
        self.dashboard_repository = dashboard_repository
        self.widget_template_repository = widget_template_repository
        self.widget_insight_repository = widget_insight_repository
        self.bonus_points_repository = bonus_points_repository
        self.leaderboard_result_repository = leaderboard_result_repository
        self.dashboard_user_repository = dashboard_user_repository
        self.edit_session_repository = edit_session_repository
        self.dashboard_activity_repository = dashboard_activity_repository
        self.widget_activity_repository = widget_activity_repository
        super().__init__(widget_repository)

    def create_widget(self, schema, background_tasks):
        widget_settings = schema.dict().get("settings")
        if widget_settings:
            schema.settings = None
            settings_schema = WidgetSettingsRequestDto.parse_obj(widget_settings)
        else:
            settings_schema = WidgetSettingsRequestDto()
        widget = super().add(schema)
        settings_schema.widget_id = widget.id
        self.widget_settings_repository.create(settings_schema)

        self.dashboard_activity_repository.create(
            self.dashboard_activity_repository.create_widget_added_activity_schema(
                widget
            )
        )
        self.widget_activity_repository.create(
            self.widget_activity_repository.create_widget_added_activity_schema(widget)
        )

        return widget

    def bulk_create_widgets(  # noqa: C901
        self,
        widgets,
        user,
    ):
        dashboard_id = widgets.dashboard_id
        widgets_count = self.widget_repository.filter_by_dict(
            {"dashboard_id": dashboard_id}
        ).count()
        widget_schemas = []
        widget_settings_schemas = []
        for i, schema in enumerate(widgets.widgets, start=widgets_count + 1):
            widget_schema = WidgetRequestDto.parse_obj(
                schema.dict()
                | {
                    "dashboard_id": dashboard_id,
                    "order": i,
                    "created_by": user.id,
                    "updated_by": user.id,
                }
            )
            if widget_schema.settings:
                widget_settings_schema = widget_schema.settings
                widget_schema.settings = None
            else:
                widget_settings_schema = WidgetSettingsRequestDto()
            widget_settings_schema.created_by = user.id
            widget_settings_schema.updated_by = user.id
            widget_schemas.append(widget_schema)
            widget_settings_schemas.append(widget_settings_schema)

        widget_instances = list(
            self.widget_repository.bulk_create_returning(
                [s.dict() for s in widget_schemas]
            )
        )

        self.widget_activity_repository.bulk_create(
            [
                self.widget_activity_repository.create_widget_added_activity_schema(
                    widget
                )
                for widget in widget_instances
            ]
        )
        self.dashboard_activity_repository.bulk_create(
            [
                self.dashboard_activity_repository.create_widget_added_activity_schema(
                    widget
                )
                for widget in widget_instances
            ]
        )

        for i, widget_settings_schema in enumerate(widget_settings_schemas):
            widget_settings_schema.widget_id = widget_instances[i].id
        self.widget_settings_repository.bulk_create(
            [s.dict() for s in widget_settings_schemas]
        )

        relation_id_to_dataset_schema = {}
        for i, widget_schema in enumerate(widgets.widgets):
            for schema in widget_schema.datasets or []:
                dataset_schema = DatasetRequestDto.parse_obj(
                    schema.dict() | {"widget_id": widget_instances[i].id}
                )
                dataset_schema.created_by = user.id
                dataset_schema.updated_by = user.id
                relation_id_to_dataset_schema[schema.id] = dataset_schema
        relation_id_to_dataset_instance = dict(
            zip(
                list(relation_id_to_dataset_schema.keys()),
                list(
                    self.dataset_repository.bulk_create_returning(
                        [s.dict() for s in relation_id_to_dataset_schema.values()]
                    )
                ),
                strict=True,
            )
        )

        formula_schemas = []
        for i, widget_schema in enumerate(widgets.widgets):
            for schema in widget_schema.formula or []:
                formula_schema = FormulaRequestDto.parse_obj(
                    schema.dict() | {"widget_id": widget_instances[i].id}
                )
                if formula_schema.type_ == WidgetFormulaTypes.DATASET:
                    try:
                        dataset_instance = relation_id_to_dataset_instance[
                            int(formula_schema.value)
                        ]
                    except KeyError:
                        raise ValidationError(
                            detail="Formula refers to a not provided dataset."
                        )
                    formula_schema.value = str(dataset_instance.id)
                formula_schema.created_by = user.id
                formula_schema.updated_by = user.id
                formula_schemas.append(formula_schema)
        self.formula_repository.bulk_create([s.dict() for s in formula_schemas])

        parameter_schemas = []
        for i, widget_schema in enumerate(widgets.widgets):
            for schema in widget_schema.parameters or []:
                parameter_schema = ParameterRequestDto.parse_obj(
                    schema.dict() | {"widget_id": widget_instances[i].id}
                )
                parameter_schema.created_by = user.id
                parameter_schema.updated_by = user.id
                parameter_schemas.append(parameter_schema)
        self.parameter_repository.bulk_create([s.dict() for s in parameter_schemas])

        return self.widget_repository.filter_by_dict(
            {"id__in": [widget.id for widget in widget_instances]}, eager=True
        ).all()

    def change_settings(
        self,
        id_,
        schema,
        background_tasks,
        user_id,
    ):
        widget = self.widget_repository.read_by_id(id_)
        new_settings = None
        if widget.settings:
            old_settings_schema = WidgetSettingsRequestDto.from_orm(widget.settings)
            old_settings_dict = old_settings_schema.dict()
            new_settings_dict = schema.dict()
            if requires_patch(old_settings_dict, new_settings_dict):
                new_settings = self._build_new_widget_settings_from_old_widget_settings(
                    widget=widget,
                    old_settings_schema=old_settings_schema,
                    new_settings_schema=schema,
                    user_id=user_id,
                )
        else:
            old_settings_schema = WidgetSettingsRequestDto()
            settings_schema = WidgetSettingsRequestDto(widget_id=id_)
            if schema.height:
                settings_schema.height = schema.height
            if schema.width:
                settings_schema.width = schema.width
            new_settings = self.widget_settings_repository.create(settings_schema)

        if widget.is_leaderboard_root and new_settings:
            self.handle_leaderboard_change_settings(
                old_settings_schema, new_settings, background_tasks
            )

        return widget

    def _build_new_widget_settings_from_old_widget_settings(
        self,
        widget: Widget,
        old_settings_schema: WidgetSettingsRequestDto,
        new_settings_schema: UpdateWidgetSettingsDto,
        user_id: int,
    ) -> WidgetSettings:
        new_settings: WidgetSettings = self.widget_settings_repository.update(
            id=widget.settings.id, schema=new_settings_schema  # type: ignore
        )
        self.dashboard_activity_repository.create(
            self.dashboard_activity_repository.create_widget_edited_activity_schema(
                widget=widget, actor_id=user_id
            )
        )
        widget_activities = [
            self.widget_activity_repository.create_widget_settings_edited_activity_schema(
                widget=widget, actor_id=user_id
            )
        ]
        if (
            widget.type_id == WidgetTypeIds.CHART
            and old_settings_schema.chart_type != new_settings.chart_type
        ):
            widget_activities.append(
                WidgetActivityRequestDto(
                    widget_id=widget.id,  # type: ignore
                    actor_id=user_id,
                    activity_type=WidgetActivityTypes.chart_type_edited,
                    details={
                        "chartType": new_settings.chart_type,
                        "oldChartType": old_settings_schema.chart_type,
                    },
                )
            )
        self.widget_activity_repository.bulk_create(widget_activities)
        return new_settings

    def handle_leaderboard_change_settings(
        self, old_settings_schema, new_settings, background_tasks
    ):
        old_participants = old_settings_schema.participants or []
        new_participants = new_settings.participants or []
        added_leaderboard_participants = [
            x for x in new_participants if x not in old_participants
        ]
        if added_leaderboard_participants:
            background_tasks.add_task(
                handle_leaderboard_participants_added,
                self,
                new_settings.widget_id,
                added_leaderboard_participants,
            )

        removed_leaderboard_participants = [
            x for x in old_participants if x not in new_participants
        ]
        if removed_leaderboard_participants:
            background_tasks.add_task(
                handle_leaderboard_participants_removed,
                self,
                new_settings.widget_id,
                removed_leaderboard_participants,
            )

        handle_leaderboard_settings_updated(self, new_settings.id)

    def leaderboard_bonus_points(self, id_):
        return self.bonus_points_repository.filter_by_dict(
            {"widget_id": id_, "end_date__gt": now().date()}
        ).all()

    def duplicate(self, id_, schema, user_id, background_tasks):
        old_widget = self.get_by_id(id_)
        new_widget_schema = WidgetRequestDto.from_orm(old_widget)
        new_widget_schema.created_by = user_id
        new_widget_schema.is_leaderboard_root = False
        new_widget_schema.parent_id = id_
        widgets = self.widget_repository.filter_by_dict(
            {"dashboard_id": new_widget_schema.dashboard_id}
        )
        new_widget_schema.order = widgets.count() + 1
        new_widget_schema.settings = WidgetSettingsRequestDto().from_orm(
            old_widget.settings
        )
        new_widget_schema.settings.x_axis = schema.x_axis
        new_widget_schema.settings.y_axis = schema.y_axis
        new_widget_schema.created_by = user_id
        return self.create_widget(new_widget_schema, background_tasks)

    def duplicate_leaderboard_widget_to_widget(
        self, from_widget_id, to_widget_id, user_id
    ):
        old_widget = self.widget_repository.filter_by_dict(
            {"id": to_widget_id}, eager=True
        ).first()
        if not old_widget or old_widget.created_by != user_id:
            raise ValidationError(detail="This widget does not belong to user")
        if (
            old_widget.is_leaderboard_root
            and self.widget_repository.filter_by_dict(
                {"parent_id": old_widget.id}
            ).count()
        ):
            raise ValidationError(detail="This widget is a leaderboard in itself")

        leaderboard_widget = self.widget_repository.filter_by_dict(
            {"id": from_widget_id}, eager=True
        ).first()
        new_widget_schema = WidgetRequestDto.from_orm(old_widget)
        new_widget_schema.settings = None
        new_widget_schema.is_leaderboard_root = False
        new_widget_schema.parent_id = from_widget_id
        new_widget_settings_schema = WidgetSettingsRequestDto.from_orm(
            old_widget.settings
        )
        new_widget_settings_schema.participants = (
            leaderboard_widget.settings.participants
        )
        new_widget_settings_schema.leaderboard_ranking_rule = (
            leaderboard_widget.settings.leaderboard_ranking_rule
        )
        new_widget_settings_schema.is_leaderboard_bonus_triggers_enabled = (
            leaderboard_widget.settings.is_leaderboard_bonus_triggers_enabled
        )
        new_widget_settings_schema.start_date = leaderboard_widget.settings.start_date
        new_widget_settings_schema.end_date = leaderboard_widget.settings.end_date
        self.widget_settings_repository.update(
            old_widget.settings.id, new_widget_settings_schema
        )
        return self.widget_repository.update(
            old_widget.id, new_widget_schema, eager=True
        )

    def recently_used_widgets(self, schema, user_id):
        query = self.widget_repository.filter_by_dict({"name": schema.name})
        query = query.join(Dashboard)
        for eager in getattr(Widget, "eagers", []):
            query = query.options(joinedload(getattr(Widget, eager)))
        query = query.filter(
            Dashboard.module == schema.module,
            Widget.created_by == user_id,
            Widget.created_at >= datetime.utcnow() - relativedelta(months=1),
        )
        widgets = self.widget_repository.order_query(query, schema.ordering)
        return paginate(widgets, schema.page, schema.per_page)

    def get_list(self, schema, eager=False):
        return self._repository.list(schema, eager)

    def get_insights(self, schema):
        return self.widget_insight_repository.list(schema)

    def add_insight(self, schema):
        return self.widget_insight_repository.create(schema)

    def get_list_leaderboards(self, schema, user_id):
        return self._repository.list_leaderboards(schema, user_id)

    def delete_widget(self, id_, background_tasks: BackgroundTasks, user_id: int):
        widget = self.get_by_id(id_)
        if widget.is_leaderboard_root:
            background_tasks.add_task(handle_leaderboard_removed, self, id_)

        self.dashboard_activity_repository.create(
            self.dashboard_activity_repository.create_widget_deleted_activity_schema(
                widget=widget, actor_id=user_id
            )
        )
        return super().remove_by_id(id_)

    def get_list_leaderboard_results(self, schema):
        return self.leaderboard_result_repository.list(schema)

    def get_list_widget_activity(self, schema: FilterWidgetActivityDto):
        return self.widget_activity_repository.list(schema)

    def get_widgets_layout(self, schema: FilterWidgetDto):
        query = self.widget_repository.filter(schema)
        if schema.ordering:
            query = self.widget_repository.order_query(query, schema.ordering)
        return query.all()

    def update_widget(self, id_: int, schema: UpdateWidgetDto, user_id: int):
        old_widget = self.get_by_id(id_)
        old_widget_dict = UpdateWidgetDto.from_orm(old_widget).dict()
        new_widget_dict = schema.dict()
        if requires_patch(old_widget_dict, new_widget_dict):
            new_widget = self.patch(id_, schema)
            self.dashboard_activity_repository.create(
                self.dashboard_activity_repository.create_widget_edited_activity_schema(
                    widget=new_widget, actor_id=user_id
                )
            )
            self.widget_activity_repository.create(
                self.widget_activity_repository.create_widget_edited_activity_schema(
                    widget=new_widget, actor_id=user_id
                )
            )
            return new_widget
        return old_widget


def get_widget_service(db=Depends(get_db)):
    widget_repository = WidgetRepository(db)
    widget_template_repository = WidgetTemplateRepository(db)
    dataset_repository = DatasetRepository(db)
    widget_settings_repository = WidgetSettingsRepository(db)
    parameter_repository = ParameterRepository(db)
    formula_repository = FormulaRepository(db)
    widget_category_repository = WidgetCategoryRepository(db)
    dashboard_repository = DashboardRepository(db)
    widget_insight_repository = WidgetInsightRepository(db)
    bonus_points_repository = BonusPointsRepository(db)
    leaderboard_result_repository = LeaderboardResultRepository(db)
    dashboard_user_repository = DashboardUserRepository(db)
    edit_session_repository = EditSessionRepository(db)
    dashboard_activity_repository = DashboardActivityRepository(db)
    widget_activity_repository = WidgetActivityRepository(db)
    return WidgetService(
        widget_repository=widget_repository,
        dataset_repository=dataset_repository,
        widget_settings_repository=widget_settings_repository,
        parameter_repository=parameter_repository,
        formula_repository=formula_repository,
        widget_category_repository=widget_category_repository,
        dashboard_repository=dashboard_repository,
        widget_template_repository=widget_template_repository,
        widget_insight_repository=widget_insight_repository,
        bonus_points_repository=bonus_points_repository,
        leaderboard_result_repository=leaderboard_result_repository,
        dashboard_user_repository=dashboard_user_repository,
        edit_session_repository=edit_session_repository,
        dashboard_activity_repository=dashboard_activity_repository,
        widget_activity_repository=widget_activity_repository,
    )
