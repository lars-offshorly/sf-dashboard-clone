from typing import Optional

import requests
from celery.utils.log import get_task_logger  # type: ignore

from celery_app import app
from core.models.commons.database import get_session
from core.services.bonus_points import get_bonus_points_service
from core.services.domain.modules.data_formulation.exceptions import (
    DownloadTaskIsPendingException,
)
from core.services.leaderboard_result import get_leaderboard_result_service
from core.services.widget import get_widget_service

logger = get_task_logger(__name__)


@app.task
def update_leaderboards():
    with get_session() as session:
        widget_service = get_widget_service(session)
        leaderboard_widgets = (
            widget_service.widget_repository.filter_leaderboards().all()
        )
        for leaderboard in leaderboard_widgets:
            update_leaderboard.delay(leaderboard.id)


@app.task(
    bind=True,
    max_retries=15,
    default_retry_delay=5,
    autoretry_for=(requests.exceptions.RequestException,),
)
def update_leaderboard(
    self,
    pk: int,
    recalculate_bonus_points: bool = True,
    data_formulation_download_task_id: Optional[str] = None,
):
    with get_session() as session:
        try:
            leaderboard_result_service = get_leaderboard_result_service(session)
            bonus_points_service = get_bonus_points_service(session)
            leaderboard = (
                leaderboard_result_service.widget_repository.filter_leaderboards(
                    pk
                ).first()
            )
            if not leaderboard:
                return

            raw_leaderboard_results = leaderboard_result_service.get_results(
                leaderboard,
                data_formulation_download_task_id=data_formulation_download_task_id,
            )
            results_w_old_bonus_points = (
                leaderboard_result_service.create_daily_leaderboard_results(
                    leaderboard, raw_leaderboard_results
                )
            )
            if (
                not recalculate_bonus_points
                or not leaderboard.settings.is_leaderboard_bonus_triggers_enabled
            ):
                return

            bonus_points_service.calculate_new_bonus_points_for_leaderboard(leaderboard)
            leaderboard_result_service.create_daily_leaderboard_results(
                leaderboard, raw_leaderboard_results
            )
            logger.info("Finished updating results for leaderboard %d", pk)
        except DownloadTaskIsPendingException as e:
            self.retry(args=[pk, recalculate_bonus_points, e.task_id], kwargs={})
        except Exception as e:
            raise e
