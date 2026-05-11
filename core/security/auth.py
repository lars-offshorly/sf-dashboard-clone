import json
import logging
from typing import Optional

from fastapi import Depends, Request
from fastapi.security import HTTPBearer
from fastapi.security.utils import get_authorization_scheme_param

from core.dto.common.user import User
from core.exceptions import NotAuthorizedError, OrganizationNotFoundError
from core.util import redis_cache
from core.util.tenant_utils import TenantSession, get_cached_organization
from core.models.commons.database import get_db

logger = logging.getLogger(__name__)


class DashboardAuth(HTTPBearer):
    user: Optional[User] = None

    async def __call__(self, request: Request, session: TenantSession = Depends(get_db)) -> Optional[User]:  # type: ignore
        authorization = request.headers.get("Authorization")
        scheme, param = get_authorization_scheme_param(authorization)
        if not authorization or scheme.lower() != "bearer":
            if self.auto_error:
                raise NotAuthorizedError

        user_cache = redis_cache.cache.get(f":1:{param}")
        if not user_cache:
            raise NotAuthorizedError(detail="Invalid token.")

        user_info = json.loads(json.loads(user_cache)).get("user", {})
        user = User(
            id=user_info["id"],
            is_email_confirmed=user_info["is_email_confirmed"],
            is_authenticated=True,
            token=param,
            role=user_info["role"],
            role_permissions=user_info["role_permissions"],
            organization_id=user_info["organization_id"],
        )

        self._set_organization_for_user(user, session)

        return user

    def _set_organization_for_user(self, user, session):
        try:
            organization = get_cached_organization(session, id_=user.organization_id)
        except OrganizationNotFoundError:
            logger.warning("Could not resolve organization for user %s", user)
            raise NotAuthorizedError(detail="Invalid token.")
        session.next_schema(organization.schema_name)


auth_schema = DashboardAuth()


async def is_authenticated(user: User = Depends(auth_schema)):
    return user
