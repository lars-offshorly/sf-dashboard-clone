from typing import List

from sqlalchemy import update
from sqlalchemy.orm import Query

from core.common.pagination import paginate
from core.models import Folder
from core.repository.base_repository import BaseRepository
from core.util.query_builder import get_order_attr
from core.util.tenant_utils import TenantSession


class FolderRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, Folder)

    def filter(self, schema, eager=False, exclude_none=False):
        query = super().filter(schema, eager, exclude_none)
        return query.filter(self.model.created_by == schema.user_id)

    def list(self, schema, eager=False, exclude_none=True):
        query = self.filter(schema, eager)
        query = self.order_query(query, schema)

        return paginate(query, schema.page, schema.per_page)

    def _reassign_positions(self, query, schema):
        ordering = schema.ordering
        order_attr = get_order_attr(Folder, ordering)
        if order_attr is not None:
            query = query.order_by(order_attr)

        mappings = []
        rank = 1
        for folder in query.all():
            mappings.append({"id": folder.id, "position": rank})
            rank += 1
            if len(mappings) == 300:
                self.session.execute(update(Folder), mappings)
                self.session.commit()
                mappings = []
        if mappings:
            self.session.execute(update(Folder), mappings)
            self.session.commit()

    # pylint: disable=arguments-renamed,
    def order_query(self, query: Query, schema) -> Query:
        if (
            schema.ordering in {"name", "-name", "created_at", "-created_at"}
            and not schema.name
        ):
            self._reassign_positions(query, schema)
        return super().order_query(query, schema.ordering)

    def bulk_delete(self, ids: List[int], force: bool = False):
        if force:
            self.session.query(self.model).filter(self.model.id.in_(ids)).delete(
                synchronize_session=False
            )
        else:
            self.session.bulk_update_mappings(
                self.model,
                [{"id": id_, "deleted": True, "position": None} for id_ in ids],
            )
        self.session.commit()
