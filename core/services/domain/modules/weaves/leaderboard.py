from typing import List, Dict, Optional, Any
from datetime import datetime
from core.dto.request.weaves import (
    WeavesFormCellDto,
    WeavesSheetCellDto,
    WeavesSheetSourceDto,
    WeavesFormSourceDto,
)
from core.models import Widget
from core.util.utils import int_or_float


def extract_results_from_weaves_form(
    form_responses: List[Dict],
    form: WeavesFormSourceDto,
    leaderboard: Widget,
):
    participants = set(leaderboard.settings.participants)
    for response in form_responses:
        user_id, value = None, None

        for cell_data in response.get("cells", []):
            cell = WeavesFormCellDto(**cell_data)

            if not _is_date_within_period(
                cell.created_at,
                None,
                leaderboard.settings.start_date,
                leaderboard.settings.end_date,
            ):
                break

            if cell.column_id == form.participants_form_field_id:
                if clean_value(cell.response) not in participants:
                    break
                user_id = clean_value(cell.response)

            if cell.column_id == form.results_form_field_id:
                value = cell.response

        if user_id is not None and value is not None:
            yield user_id, value


def extract_results_from_weaves_sheet(
    sheet_responses: List[Dict],
    sheet: WeavesSheetSourceDto,
    leaderboard: Widget,
):
    participants = set(leaderboard.settings.participants)
    x_position_to_participant = {}

    for cell_data in filter(
        lambda c: c["yPosition"] == sheet.participants_column_index, sheet_responses
    ):
        cell = WeavesSheetCellDto(**cell_data)
        user_id = clean_value(cell.value)
        if user_id in participants:
            x_position_to_participant[cell.x_position] = user_id

    for cell_data in filter(
        lambda c: c["yPosition"] == sheet.results_column_index, sheet_responses
    ):
        cell = WeavesSheetCellDto(**cell_data)

        if cell.x_position not in x_position_to_participant:
            continue

        if not _is_date_within_period(
            cell.created_at,
            cell.updated_at,
            leaderboard.settings.start_date,
            leaderboard.settings.end_date,
        ):
            continue

        user_id = x_position_to_participant[cell.x_position]
        yield user_id, cell.value


def _is_date_within_period(
    created_at: datetime,
    updated_at: Optional[datetime] = None,
    leaderboard_start_date: Optional[datetime] = None,
    leaderboard_end_date: Optional[datetime] = None,
):
    target_date = (updated_at or created_at).date()
    if leaderboard_start_date and leaderboard_end_date:
        return leaderboard_start_date <= target_date <= leaderboard_end_date
    elif leaderboard_start_date:
        return target_date >= leaderboard_start_date
    elif leaderboard_end_date:
        return target_date <= leaderboard_end_date
    return True


def clean_value(v: Any) -> Any:
    if isinstance(v, str):
        v = v.strip('\\"')
        if int_or_float(v) is not None:
            return int_or_float(v)
    return v
