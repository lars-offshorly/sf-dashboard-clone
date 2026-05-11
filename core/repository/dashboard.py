from typing import Optional

from sqlalchemy import and_, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Query, contains_eager

from core.common.enum import DashboardModules, DashboardTemplateUID
from core.common.pagination import paginate
from core.dto.request.dashboard import CreateDashboardDto
from core.exceptions import DuplicatedError, NotFoundError, PermissionDenied
from core.models import Dashboard, DashboardTemplate, DashboardUser
from core.repository.base_repository import BaseRepository
from core.util.constants import DASHBOARD_TEMPLATE_UID_PERMISSIONS_MAP
from core.util.permissions import has_dashboard_permissions
from core.util.query_builder import get_order_attr
from core.util.tenant_utils import TenantSession


class DashboardRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, Dashboard)

    def list(self, schema, eager=False, exclude_none=True, user_permissions=None):
        query = self.filter(schema, eager, user_permissions=user_permissions)
        query = self.order_query(query, schema, user_permissions)
        return paginate(query, schema.page, schema.per_page)

    def filter(self, schema, eager=False, exclude_none=False, user_permissions=None):
        if user_permissions is None:
            raise PermissionDenied

        query = super().filter(schema, eager, exclude_none)

        query = query.join(
            DashboardUser,
            and_(
                DashboardUser.dashboard_id == Dashboard.id,
                DashboardUser.deleted.is_(False),
            ),
        ).options(contains_eager(self.model.dashboard_users))

        if schema.dict().get("user_id"):
            query = query.filter(DashboardUser.user_id == schema.user_id)

        if schema.dict().get("type_"):
            query = query.filter(DashboardUser.type_.in_(schema.type_))

        if schema.dict().get("folder_id") is not None:
            if schema.folder_id == 0:
                query = query.filter(DashboardUser.folder_id.is_(None))
            else:
                query = query.filter(DashboardUser.folder_id == schema.folder_id)

        if schema.dict().get("is_default") is not None:
            query = query.filter(DashboardUser.is_default == schema.is_default)

        if schema.dict().get("is_favorite") is not None:
            query = query.filter(DashboardUser.is_favorite == schema.is_favorite)

        if schema.dict().get("exclude_id__in"):
            exclude_ids = [int(id_) for id_ in schema.exclude_id__in.split(",")]
            query = query.filter(~Dashboard.id.in_(exclude_ids))

        template_uids = [
            DashboardTemplateUID(uid).name
            for uid in DASHBOARD_TEMPLATE_UID_PERMISSIONS_MAP
        ]
        dashboards_to_check_query = query.filter(
            Dashboard.dashboard_template.has(DashboardTemplate.uid.in_(template_uids))
        )
        dashboards_to_check = dashboards_to_check_query.all()
        if dashboards_to_check:
            exclude_dashboard_ids = [
                dashboard.id
                for dashboard in dashboards_to_check
                if not has_dashboard_permissions(
                    user_permissions, dashboard.dashboard_template.uid.value
                )
            ]
            query = query.filter(~Dashboard.id.in_(exclude_dashboard_ids))

        return query

    def _reassign_favorite_positions(self, query, schema):
        ordering = schema.ordering
        copied_query = query
        copied_query = copied_query.filter(DashboardUser.is_favorite.is_(True))
        order_attr = get_order_attr(self.model, ordering)
        if order_attr is not None:
            copied_query = copied_query.order_by(order_attr)
        copied_query = copied_query.order_by(
            getattr(DashboardUser, "favorite_position").asc()
        )

        mappings = []
        rank = 1
        for dashboard in copied_query.all():
            mappings.append(
                {"id": dashboard.dashboard_users[0].id, "favorite_position": rank}
            )
            rank += 1
            if len(mappings) == 300:
                self.session.execute(update(DashboardUser), mappings)
                self.session.commit()
                mappings = []
        if mappings:
            self.session.execute(update(DashboardUser), mappings)
            self.session.commit()

    def _reassign_positions(self, query, schema):
        self._reassign_favorite_positions(query, schema)
        ordering = schema.ordering
        mappings = []
        rank = 1
        if not schema.module or schema.module == DashboardModules.dashboards:
            order_query = [getattr(DashboardUser, "folder_id").asc()]
            order_attr = get_order_attr(Dashboard, ordering)
            if order_attr is not None:
                order_query.append(order_attr)
            order_query.append(getattr(DashboardUser, "position").asc())
            query = query.order_by(*order_query)

            folder_id = -1
            for dashboard in query.all():
                if dashboard.dashboard_users[0].folder_id != folder_id:
                    folder_id = dashboard.dashboard_users[0].folder_id
                    rank = 1
                else:
                    rank += 1
                mappings.append(
                    {"id": dashboard.dashboard_users[0].id, "position": rank}
                )
                if len(mappings) == 300:
                    self.session.execute(update(DashboardUser), mappings)
                    self.session.commit()
                    mappings = []
        else:
            order_attr = get_order_attr(Dashboard, ordering)
            if order_attr is not None:
                query = query.order_by(order_attr)
            query = query.order_by(getattr(DashboardUser, "module_position").asc())
            for dashboard in query.all():
                mappings.append(
                    {"id": dashboard.dashboard_users[0].id, "module_position": rank}
                )
                rank += 1
                if len(mappings) == 300:
                    self.session.execute(update(DashboardUser), mappings)
                    self.session.commit()
                    mappings = []
        if mappings:
            self.session.execute(update(DashboardUser), mappings)
            self.session.commit()

    # pylint: disable=duplicate-code, arguments-differ
    def order_query(self, query: Query, schema, user_permissions) -> Query:  # type: ignore
        ordering = schema.ordering
        order_query = []
        if (
            ordering in {"name", "-name", "created_at", "-created_at"}
            and not any(
                {
                    schema.name,
                    schema.relation_id,
                    schema.relation_type,
                    schema.type_,
                    schema.is_default,
                    schema.is_favorite,
                    schema.exclude_id__in,
                }
            )
            and (schema.folder_id is None or schema.folder_id == 0)
        ):
            schema.folder_id = None
            self._reassign_positions(
                query=self.filter(
                    schema, eager=True, user_permissions=user_permissions
                ),
                schema=schema,
            )
        # todo remove additional ordering attr when reassign positions logic moved to new endpoint
        ordering = ordering.split(",")
        if (
            schema.module in [None, DashboardModules.dashboards]
            and "position" not in ordering
        ):
            ordering.append("position")
        elif schema.module in DashboardModules.items(
            exclude=[DashboardModules.dashboards]
        ):
            ordering.append("module_position")
        for field in ordering:
            order_attr = get_order_attr(self.model, field)
            if order_attr is not None:
                order_query.append(order_attr)

            order_attr = get_order_attr(DashboardUser, field)
            if order_attr is not None:
                order_query.append(order_attr)

        if order_query:
            query = query.order_by(*order_query)

        return query

    # pylint: disable=arguments-renamed
    def read_by_id(self, id_: int, eager=False, user_id: Optional[int] = None):
        query = self.session.query(self.model).filter(
            self.model.id == id_, self.model.deleted.is_(False)
        )
        query = query.join(
            DashboardUser,
            and_(
                DashboardUser.dashboard_id == Dashboard.id,
                DashboardUser.deleted.is_(False),
            ),
        ).options(contains_eager(self.model.dashboard_users))
        if user_id:
            query = query.filter(DashboardUser.user_id == user_id)
        query = query.first()
        if not query:
            raise NotFoundError
        return query

    def update(self, id: int, schema, user_id: Optional[int] = None):
        try:
            self.session.query(self.model).filter(self.model.id == id).update(
                schema.dict(exclude_none=True)
            )
            self.session.commit()
            return self.read_by_id(id, user_id=user_id, eager=False)
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )

    # pylint: enable=arguments-renamed, duplicate-code

    def get_or_create_by_default_template(self, template):
        dashboard = self.filter_by_dict({"dashboard_template_id": template.id}).first()
        if not dashboard:
            dashboard = self.create(
                CreateDashboardDto(
                    name=template.name,
                    color=template.color,
                    module=template.module,
                    created_by=template.created_by,
                    dashboard_template_id=template.id,
                    integration=template.integration,
                )
            )
        return dashboard

    def filter_by_default_user_dashboard(self, template, user_id):
        query = (
            self.filter_by_dict(
                {"dashboard_template_id": template.id, "created_by": user_id}
            )
            .join(
                DashboardUser,
                and_(
                    DashboardUser.dashboard_id == Dashboard.id,
                    DashboardUser.deleted.is_(False),
                ),
            )
            .filter(DashboardUser.is_default.is_(True))
        )
        return query.first()
