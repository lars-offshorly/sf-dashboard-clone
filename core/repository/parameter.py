from sqlalchemy.exc import IntegrityError

from core.exceptions import DuplicatedError
from core.models import Parameter
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class ParameterRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session = session
        super().__init__(session, Parameter)

    def update(self, id: int, schema, eager=False):
        try:
            self.session.query(self.model).filter(self.model.id == id).update(
                schema.dict(exclude_unset=True)
            )
            self.session.commit()
            return self.read_by_id(id, eager=eager)
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )
