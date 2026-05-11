from typing import Optional

from sqlalchemy import and_, or_, func
from sqlalchemy.orm import Query, joinedload

from core.common.enum import WidgetTypeIds
from core.common.pagination import paginate
from core.models import Widget, WidgetSettings
from core.repository.base_repository import BaseRepository
from core.util.datetime import now
from core.util.query_builder import dict_to_sqlalchemy_filter_options, get_order_attr
from core.util.tenant_utils import TenantSession


class WidgetRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, Widget)

    def list(self, schema, eager=False, exclude_none=True):
        query = self.filter(schema, eager)
        query = self.order_query(query, schema.ordering)

        return paginate(query, schema.page, schema.per_page)

    def filter(self, schema, eager=False, exclude_none=True):
        schema_as_dict = schema.dict(exclude_none=exclude_none)
        filter_options = dict_to_sqlalchemy_filter_options(
            self.model, {"deleted": False, **schema_as_dict}
        )
        query = self.session.query(self.model)

        axis_filters = []
        axis_fields = ["x_axis", "y_axis"]
        for field in axis_fields:
            lte_field = f"{field}_lte"
            gte_field = f"{field}_gte"
            if schema_as_dict.get(lte_field) is not None:
                axis_filters.append(
                    getattr(WidgetSettings, field) <= schema_as_dict[lte_field]
                )
            if schema_as_dict.get(gte_field) is not None:
                axis_filters.append(
                    getattr(WidgetSettings, field) >= schema_as_dict[gte_field]
                )

        if axis_filters:
            query = query.join(WidgetSettings).filter(and_(*axis_filters))

        if eager:
            for eager in getattr(self.model, "eagers", []):
                query = query.options(joinedload(getattr(self.model, eager)))

        query = query.filter(filter_options)

        return query

    def list_leaderboards(self, schema, user_id, eager=False):
        query = self.filter(schema, eager)
        query = query.join(WidgetSettings).filter(
            and_(
                Widget.is_leaderboard_root.is_(True),
                or_(
                    Widget.created_by == user_id,
                    WidgetSettings.participants.overlap([user_id]),
                ),
            )
        )
        query = self.order_query(query, schema.ordering)

        return paginate(query, schema.page, schema.per_page)

    def filter_leaderboards(self, pk: Optional[int] = None):
        query = (
            self.filter_by_dict(
                (
                    {"type_id": WidgetTypeIds.LEADERBOARD, "is_leaderboard_root": True}
                    if not pk
                    else {"id": pk}
                ),
                eager=True,
            )
            .join(Widget.settings)
            .filter(
                func.array_length(WidgetSettings.participants, 1) > 0,
            )
        )
        if not pk:
            query = query.filter(
                or_(
                    and_(
                        WidgetSettings.start_date.is_(None),
                        WidgetSettings.end_date.is_(None),
                    ),
                    and_(
                        WidgetSettings.start_date.is_(None),
                        WidgetSettings.end_date >= now().date(),
                    ),
                    and_(
                        WidgetSettings.start_date.is_not(None),
                        WidgetSettings.status == "Ongoing",  # type: ignore
                    ),
                ),
            )
        return query

    def order_query(self, query: Query, ordering: str) -> Query:
        order_query = []
        for field in ordering.split(","):
            if field not in ["x_axis", "y_axis", "-x_axis", "-y_axis"]:
                order_attr = get_order_attr(self.model, field)
                if order_attr is not None:
                    order_query.append(order_attr)
            else:
                query = query.join(WidgetSettings)
                order_attr = get_order_attr(WidgetSettings, field)
                if order_attr is not None:
                    order_query.append(order_attr)
        if order_query:
            query = query.order_by(*order_query)
        return query
