from sqlalchemy.exc import IntegrityError

from core.exceptions import DuplicatedError
from core.models import Dataset
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class DatasetRepository(BaseRepository):
    def __init__(self, session: TenantSession):
        self.session_factory = session
        super().__init__(session, Dataset)

    def update(self, id: int, schema, eager=False):
        try:
            schema_as_dict = schema.dict(exclude_none=True)
            schema_as_dict.setdefault("as_of_date", None)
            self.session.query(self.model).filter(self.model.id == id).update(
                schema_as_dict
            )
            self.session.commit()
            return self.read_by_id(id, eager=eager)
        except IntegrityError as e:
            raise DuplicatedError(
                detail="Object already exists with this attributes",
            )
