import datetime
from collections import defaultdict
from typing import Sequence, Callable

from fastapi import Depends
from sqlalchemy.orm import Session

from core.common.enum import BonusTriggerTypes
from core.models import Widget
from core.models.bonus_trigger import BonusTrigger
from core.models.commons.database import get_db
from core.models.leaderboard_result import LeaderboardResult
from core.repository.bonus_points import BonusPointsRepository
from core.repository.bonus_trigger import BonusTriggerRepository
from core.repository.leaderboard_result import LeaderboardResultRepository
from core.services import BaseService
from core.util.datetime import now


class BonusPointsService(BaseService):
    def __init__(
        self,
        bonus_points_repository: BonusPointsRepository,
        bonus_trigger_repository: BonusTriggerRepository,
        leaderboard_results_repository: LeaderboardResultRepository,
    ):
        self.bonus_points_repository = bonus_points_repository
        self.bonus_trigger_repository = bonus_trigger_repository
        self.leaderboard_results_repository = leaderboard_results_repository
        super().__init__(bonus_points_repository)

    def calculate_new_bonus_points_for_leaderboard(self, leaderboard_widget: Widget):
        existing_bonus_points = self.bonus_points_repository.filter_by_dict(
            {
                "widget_id": leaderboard_widget.id,
            },
            eager=True,
        ).all()
        existing_bonus_points_per_user_per_trigger = {
            (x.user_id, x.trigger_id): x for x in existing_bonus_points
        }

        leaderboard_results = self.leaderboard_results_repository.filter_by_dict(
            {"widget_id": leaderboard_widget.id}
        ).all()
        leaderboard_results_per_user = defaultdict(list)
        for leaderboard_result in leaderboard_results:
            leaderboard_results_per_user[leaderboard_result.user_id].append(
                leaderboard_result
            )

        bonus_points_to_update = []
        bonus_points_to_create = []

        today = now().date()

        for user_id in leaderboard_widget.settings.participants:
            for bonus_trigger in leaderboard_widget.bonus_triggers:
                if self.check_bonus_trigger(
                    bonus_trigger, leaderboard_results_per_user[user_id]
                ):
                    existing_bp = existing_bonus_points_per_user_per_trigger.get(
                        (user_id, bonus_trigger.id)
                    )
                    bp_end_date = today + datetime.timedelta(
                        days=bonus_trigger.duration_days
                    )

                    if existing_bp:
                        bonus_points_to_update.append(
                            {
                                "id": existing_bp.id,
                                "end_date": bp_end_date,
                                "points": bonus_trigger.points,
                            }
                        )
                    else:
                        bonus_points_to_create.append(
                            {
                                "user_id": user_id,
                                "trigger_id": bonus_trigger.id,
                                "end_date": bp_end_date,
                                "widget_id": leaderboard_widget.id,
                                "points": bonus_trigger.points,
                            }
                        )

        if bonus_points_to_create:
            self.bonus_points_repository.bulk_create(
                bonus_points_to_create, batch_size=300
            )

        if bonus_points_to_update:
            self.bonus_points_repository.bulk_update(bonus_points_to_update)

    def check_bonus_trigger(
        self, trigger: BonusTrigger, leaderboard_results: Sequence[LeaderboardResult]
    ):
        trigger_to_handler: dict[
            str, Callable[[BonusTrigger, Sequence[LeaderboardResult]], bool]
        ] = {
            BonusTriggerTypes.RANK_EQ_N_FOR_N_DAYS.value: self._check_rank_n_for_n_days_bonus_trigger,
            BonusTriggerTypes.RANK_GTE_N_FOR_N_DAYS.value: self._check_rank_n_for_n_days_bonus_trigger,
            BonusTriggerTypes.N_RANKS_GAIN_FOR_N_DAYS.value: self._check_n_ranks_gain_for_n_days_bonus_trigger,
        }
        handler = trigger_to_handler.get(trigger.type.value)
        return handler(trigger, leaderboard_results) if handler else False

    def _check_rank_n_for_n_days_bonus_trigger(
        self,
        trigger,
        participant_leaderboard_results,
    ):
        required_days = trigger.condition_days
        if (
            required_days is not None
            and len(participant_leaderboard_results) < required_days
        ):
            return False

        sorted_results = sorted(
            participant_leaderboard_results, key=lambda x: x.date, reverse=True
        )
        if required_days is not None:
            sorted_results = sorted_results[:required_days]

        rank_meet_conditions = {
            BonusTriggerTypes.RANK_EQ_N_FOR_N_DAYS.value: lambda x, y: x == y,
            BonusTriggerTypes.RANK_GTE_N_FOR_N_DAYS.value: lambda x, y: x >= y,
        }
        rank_meet_condition = rank_meet_conditions[trigger.type.value]

        if not all(
            rank_meet_condition(daily_result.rank, trigger.condition_value)
            for daily_result in sorted_results
        ):
            return False

        return True

    def _check_n_ranks_gain_for_n_days_bonus_trigger(
        self,
        trigger,
        participant_leaderboard_results,
    ):
        required_days = trigger.condition_days
        if (
            required_days is not None
            and len(participant_leaderboard_results) < required_days + 1
        ):
            return False

        sorted_results = sorted(
            participant_leaderboard_results, key=lambda x: x.date, reverse=True
        )
        if required_days is not None:
            sorted_results = sorted_results[: required_days + 1]

        if not all(
            sorted_results[i].rank - sorted_results[i - 1].rank
            >= trigger.condition_value
            for i in range(1, len(sorted_results))
        ):
            return False

        return True


def get_bonus_points_service(db: Session = Depends(get_db)) -> BonusPointsService:
    bonus_points_repository = BonusPointsRepository(db)
    bonus_trigger_repository = BonusTriggerRepository(db)
    leaderboard_result_repository = LeaderboardResultRepository(db)
    return BonusPointsService(
        bonus_points_repository, bonus_trigger_repository, leaderboard_result_repository
    )
