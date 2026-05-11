from typing import Dict, List

from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Query, Session, joinedload

from core.common.pagination import paginate
from core.exceptions import DuplicatedError, NotFoundError
from core.util.helpers import get_model_columns
from core.util.query_builder import dict_to_sqlalchemy_filter_options, get_order_attr
from core.util.tenant_utils import TenantSession


class BaseRepository:
    def __init__(self, session: TenantSession, model) -> None:
        self.session = session
        self.model = model

    def filter_by_dict(self, filter_kwargs, eager=False):
        filter_options = dict_to_sqlalchemy_filter_options(
            self.model, {"deleted": False, **filter_kwargs}
        )
        query = self.session.query(self.model)
        if eager:
            for eager in getattr(self.model, "eagers", []):
                query = query.options(joinedload(getattr(self.model, eager)))
        return query.filter(filter_options)

    def filter(self, schema, eager=False, exclude_none=True):
        schema_as_dict = schema.dict(exclude_none=exclude_none)
        filter_options = dict_to_sqlalchemy_filter_options(
            self.model, {"deleted": False, **schema_as_dict}
        )
        query = self.session.query(self.model)
        if eager:
            for eager in getattr(self.model, "eagers", []):
                query = query.options(joinedload(getattr(self.model, eager)))

        return query.filter(filter_options)

    def list(self, schema, eager=False, exclude_none=True):
        query = self.filter(schema, eager)
        query = self.order_query(query, schema.ordering)

        return paginate(query, schema.page, schema.per_page)

    def read_by_id(self, id: int, eager=False):
        query = self.session.query(self.model)
        if eager:
            for eager in getattr(self.model, "eagers", []):
                query = query.options(joinedload(getattr(self.model, eager)))
        query = query.filter(self.model.id == id, self.model.deleted.is_(False)).first()
        if not query:
            raise NotFoundError
        return query

    def create(self, schema):
        query = self.model(**schema.dict())
        try:
            self.session.add(query)
            self.session.commit()
            self.session.refresh(query)
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )
        return query

    def get_or_create(self, id: int, schema, eager=False):
        try:
            return self.read_by_id(id, eager=eager), False
        except NotFoundError:
            return self.create(schema), True

    def bulk_create(self, schema, batch_size=None):
        batch_size = batch_size or len(schema)
        if not batch_size:
            return
        try:
            for i in range(0, len(schema), batch_size):
                self.session.bulk_insert_mappings(
                    self.model, schema[i : i + batch_size]
                )
            self.session.commit()
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )

    def bulk_create_returning(self, schema, commit=True):
        try:
            schema = [
                {k: v for k, v in schema_.items() if k in get_model_columns(self.model)}
                for schema_ in schema
            ]
            if not schema:
                return []
            query = insert(self.model).values(schema).returning(self.model)
            query = self.session.scalars(query).all()
            if commit:
                self.session.commit()
            return query
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )

    def update(self, id: int, schema, eager=False):
        try:
            self.session.query(self.model).filter(self.model.id == id).update(
                schema.dict(exclude_none=True)
            )
            self.session.commit()
            return self.read_by_id(id, eager=eager)
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )

    def update_attr(self, id: int, column: str, value):
        try:
            self.session.query(self.model).filter(self.model.id == id).update(
                {column: value}
            )
            self.session.commit()
            return self.read_by_id(id)
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )

    def whole_update(self, id: int, schema):
        try:
            self.session.query(self.model).filter(self.model.id == id).update(
                schema.dict()
            )
            self.session.commit()
            return self.read_by_id(id)
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )

    def delete_by_id(self, id: int):
        query = self.read_by_id(id)
        if getattr(query, "deleted") is True:
            raise NotFoundError
        self.session.query(self.model).filter(self.model.id == id).update(
            {"deleted": True}
        )
        self.session.commit()

    def bulk_delete(self, ids: List[int], force: bool = False):
        if not ids:
            return
        if force:
            self.session.query(self.model).filter(self.model.id.in_(ids)).delete(
                synchronize_session=False
            )
        else:
            self.session.bulk_update_mappings(
                self.model, [{"id": id_, "deleted": True} for id_ in ids]
            )
        self.session.commit()

    def bulk_update(self, update_kwargs: List[Dict], batch_size=None):
        batch_size = batch_size or len(update_kwargs)
        if not batch_size:
            return
        for i in range(0, len(update_kwargs), batch_size):
            self.session.bulk_update_mappings(
                self.model, update_kwargs[i : i + batch_size]
            )
        self.session.commit()

    def order_query(self, query: Query, ordering) -> Query:
        order_query = []
        for field in ordering.split(","):
            order_attr = get_order_attr(self.model, field)
            if order_attr is not None:
                order_query.append(order_attr)
        if order_query:
            query = query.order_by(*order_query)
        return query

    def create_from_kwargs(self, **kwargs):
        query = self.model(**kwargs)
        self.session.add(query)
        self.session.commit()
        self.session.refresh(query)
        return query
