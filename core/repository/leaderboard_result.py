from sqlalchemy import func, over

from core.common.pagination import paginate
from core.models.leaderboard_result import LeaderboardResult
from core.repository.base_repository import BaseRepository


class LeaderboardResultRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, LeaderboardResult)

    def list(self, schema, eager=False, exclude_none=True):
        query = self.filter(schema, eager)

        if getattr(schema, "latest_date", None):
            max_date = query.with_entities(func.max(self.model.date)).scalar()
            if max_date is not None:
                query = query.filter(self.model.date == max_date)

        query = self.order_query(query, schema.ordering)
        if getattr(schema, "participants_limit", None):
            subquery = query.add_columns(
                over(
                    func.row_number(),
                    partition_by=self.model.user_id,
                ).label("row_number")
            ).subquery()
            query = query.filter(
                self.model.id.in_(
                    query.session.query(subquery.c.id)
                    .filter(subquery.c.row_number == 1)
                    .limit(schema.participants_limit)
                )
            )
        return paginate(query, schema.page, schema.per_page)
