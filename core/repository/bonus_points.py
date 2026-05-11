from core.models.bonus_points import BonusPoints
from core.repository.base_repository import BaseRepository
from core.util.datetime import now


class BonusPointsRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, BonusPoints)

    def get_active_bonus_points_for_leaderboard(self, widget_id: int):
        return self.filter_by_dict(
            {"widget_id": widget_id, "end_date_gt": now().date()}
        ).all()
