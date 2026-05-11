import csv
import datetime
from typing import Optional, Any, Dict, List, Union, Iterable

from fastapi import Depends

from core.common.enum import LeaderboardRankingRules
from core.conf import current_tenant_schema
from core.dto.request.weaves import WeavesSourceDto
from core.dto.common.organization import Organization as OrganizationDto
from core.dto.request.leaderboard_result import LeaderboardResultRequestDto
from core.models import Widget, Dataset
from core.models.commons.database import get_db
from core.repository import WidgetRepository
from core.repository.bonus_points import BonusPointsRepository
from core.repository.data_formulation import (
    DataFormulationRepository,
    get_data_formulation_repository,
)
from core.repository.leaderboard_result import LeaderboardResultRepository
from core.repository.weaves import WeavesRepository, get_weaves_repository
from core.services import BaseService
from core.services.domain.modules.weaves.leaderboard import (
    extract_results_from_weaves_sheet,
    extract_results_from_weaves_form,
    clean_value,
)
from core.services.domain.shared import download_data_formulation_task_result
from core.util.datetime import now
from core.util.tenant_utils import get_cached_organization, TenantSession
from core.util.utils import int_or_float


class LeaderboardResultService(BaseService):
    def __init__(
        self,
        leaderboard_result_repository: LeaderboardResultRepository,
        bonus_points_repository: BonusPointsRepository,
        widget_repository: WidgetRepository,
        data_formulation_repository: DataFormulationRepository,
        weaves_repository: WeavesRepository,
    ):
        self.leaderboard_result_repository = leaderboard_result_repository
        self.bonus_points_repository = bonus_points_repository
        self.widget_repository = widget_repository
        self.data_formulation_repository = data_formulation_repository
        self.weaves_repository = weaves_repository
        super().__init__(leaderboard_result_repository)

    def create_daily_leaderboard_results(
        self,
        leaderboard,
        daily_user_points: dict[int, int],
        date: Optional[datetime.date] = None,
    ):
        date = date or now().date()

        existing_results_for_this_date = (
            self.leaderboard_result_repository.filter_by_dict(
                {"widget_id": leaderboard.id, "date__eq": date}
            ).all()
        )
        if existing_results_for_this_date:
            self.leaderboard_result_repository.bulk_delete(
                [x.id for x in existing_results_for_this_date], force=True
            )

        bonus_points = (
            self.bonus_points_repository.get_active_bonus_points_for_leaderboard(
                leaderboard.id
            )
        )
        daily_user_points_with_bonuses = daily_user_points.copy()
        for bp in bonus_points:
            if bp.user_id in daily_user_points_with_bonuses:
                daily_user_points_with_bonuses[bp.user_id] += bp.points

        self.create_ranked_leaderboard_results(
            leaderboard, daily_user_points_with_bonuses, date
        )

        return self.leaderboard_result_repository.filter_by_dict(
            {"date__eq": date, "widget_id": leaderboard.id}
        ).all()

    def create_ranked_leaderboard_results(
        self, leaderboard, user_points: dict[int, int], date: datetime.date
    ):
        ranking_rule = leaderboard.settings.leaderboard_ranking_rule
        sorted_user_points = sorted(
            user_points.items(),
            key=lambda kv: kv[1],
            reverse=ranking_rule == LeaderboardRankingRules.HIGHEST_TO_LOWEST,
        )

        leaderboard_result_schemas = []

        prev_points = None
        curr_rank = 0
        for user_id, points in sorted_user_points:
            if points != prev_points:
                curr_rank += 1

            leaderboard_result_schemas.append(
                LeaderboardResultRequestDto(
                    user_id=user_id,
                    rank=curr_rank,
                    points=points,
                    widget_id=leaderboard.id,
                    date=date,
                )
            )
            prev_points = points

        if leaderboard_result_schemas:
            self.leaderboard_result_repository.bulk_create(
                leaderboard_result_schemas, batch_size=300
            )

    def get_results(
        self,
        leaderboard: Widget,
        data_formulation_download_task_id: Optional[str] = None,
    ) -> Dict[int, int]:
        organization = get_cached_organization(
            self._repository.session, schema_name=current_tenant_schema.get()
        )
        data_formulation = self.get_results_from_data_formulation(
            leaderboard, organization, data_formulation_download_task_id
        )
        weaves = self.get_results_from_weaves(leaderboard)
        return {
            u: weaves[u] + data_formulation[u]
            for u in leaderboard.settings.participants
        }

    def get_results_from_data_formulation(
        self,
        leaderboard: Widget,
        organization: OrganizationDto,
        data_formulation_download_task_id: Optional[str],
    ) -> Dict[int, int]:
        user_points_from_data_formulation = {
            user_id: 0 for user_id in leaderboard.settings.participants
        }
        datasets = [x for x in leaderboard.datasets if x.graphql_query]
        if not datasets:
            return user_points_from_data_formulation

        if len(leaderboard.settings.participants) <= 100:
            data_formulation_response = (
                self.data_formulation_repository.get_datasets_response(datasets)
                if datasets
                else {}
            )
            datasets_response: Iterable[Iterable[Dict]] = [
                x.get("groupByResponse", [])
                for x in data_formulation_response.values()  # type: ignore
                if isinstance(x, dict)
            ]
        else:
            datasets_download_task_id = data_formulation_download_task_id or (
                self.data_formulation_repository.get_datasets_download_task_id(datasets)
            )
            datasets_response = [
                csv.DictReader(output)
                for _, output in download_data_formulation_task_result(
                    datasets_download_task_id, organization.slug
                ).items()
            ]
        for dataset_idx, dataset_response in enumerate(datasets_response):
            points_multiplier = datasets[dataset_idx].condition_points
            for user_result in dataset_response or []:
                user_id: Union[str, int] = user_result["value"]
                if isinstance(user_id, str) and user_id.isnumeric():
                    user_id = int(user_id)

                points = int_or_float(user_result["functionResponse"])
                if user_id not in user_points_from_data_formulation:
                    continue
                user_points_from_data_formulation[user_id] += points * points_multiplier

        return user_points_from_data_formulation

    def get_results_from_weaves(self, leaderboard: Widget) -> Dict[int, int]:
        user_points_from_weaves = {
            user_id: 0 for user_id in leaderboard.settings.participants
        }
        datasets = [d for d in leaderboard.datasets if d.weaves_source]
        for dataset in datasets:
            weaves_source = WeavesSourceDto(**dataset.weaves_source)
            user_points_per_dataset: Dict[int, Any] = {
                user_id: [] for user_id in leaderboard.settings.participants
            }
            sheet, form = weaves_source.sheet, weaves_source.form
            if form:
                extractor = extract_results_from_weaves_form(
                    form_responses=self.weaves_repository.get_form_responses(
                        weaves_source.worksheet_id
                    ),
                    form=form,
                    leaderboard=leaderboard,
                )
            elif sheet:
                participant_and_result_column_cells = (
                    self.weaves_repository.get_worksheet_column_cells(
                        worksheet_id=weaves_source.worksheet_id,
                        y_positions=[
                            sheet.results_column_index,
                            sheet.participants_column_index,
                        ],
                    )
                )
                extractor = extract_results_from_weaves_sheet(
                    sheet_responses=participant_and_result_column_cells,
                    sheet=sheet,
                    leaderboard=leaderboard,
                )
            else:
                continue

            for user_id, value in extractor:
                self._add_weave_points(user_points_per_dataset[user_id], value, dataset)

            for user_id, values in user_points_per_dataset.items():
                user_points_from_weaves[user_id] += weaves_source.operator.aggregate(
                    values
                )
        return user_points_from_weaves

    def _add_weave_points(self, points: List, value: Any, dataset: Dataset) -> None:
        filters = {
            x.get("value")
            for x in (getattr(dataset, "filters", None) or {}).get("items", {})
        }
        multiplier = dataset.condition_points
        if filters and value in filters:
            points.append(multiplier)
            return

        value = clean_value(value)
        if not filters and int_or_float(value) is not None:
            points.append(int_or_float(value) * multiplier)


def get_leaderboard_result_service(
    session: TenantSession = Depends(get_db),
) -> LeaderboardResultService:
    leaderboard_result_repository = LeaderboardResultRepository(session)
    bonus_points_repository = BonusPointsRepository(session)
    widget_repository = WidgetRepository(session)

    organization = get_cached_organization(
        session, schema_name=current_tenant_schema.get()
    )
    data_formulation_repository = get_data_formulation_repository(organization)
    weaves_repository = get_weaves_repository(organization)
    return LeaderboardResultService(
        leaderboard_result_repository=leaderboard_result_repository,
        bonus_points_repository=bonus_points_repository,
        widget_repository=widget_repository,
        data_formulation_repository=data_formulation_repository,
        weaves_repository=weaves_repository,
    )
