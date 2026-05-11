from sqlalchemy.exc import IntegrityError

from core.exceptions import DuplicatedError, NotFoundError
from core.models import UserSettings
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class UserSettingsRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, UserSettings)

    def read_by_id(
        self, user_id: int, eager=False
    ):  # pylint: disable=arguments-renamed
        query = (
            self.session.query(self.model)
            .filter(self.model.user_id == user_id, self.model.deleted.is_(False))
            .first()
        )
        if not query:
            raise NotFoundError
        return query

    def update(
        self, user_id: int, schema, eager=False
    ):  # pylint: disable=arguments-renamed
        try:
            self.session.query(self.model).filter(self.model.user_id == user_id).update(
                schema.dict(exclude_none=True)
            )
            self.session.commit()
            return self.read_by_id(user_id, eager=eager)
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )
