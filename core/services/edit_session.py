from fastapi import Depends

from core.dto.request.edit_session import EditSessionCreateDto
from core.models.commons.database import get_db
from core.repository.edit_session import EditSessionRepository
from core.services.base_service import BaseService
from core.util.tenant_utils import TenantSession


class EditSessionService(BaseService):
    def __init__(self, repository: EditSessionRepository):
        super().__init__(repository)
        self.edit_session_repository = repository

    def get_or_create(self, id_: int, user_id: int):
        schema = EditSessionCreateDto(
            id=id_,
            dashboard_id=id_,
            created_by=user_id,
        )
        obj, _ = self.edit_session_repository.get_or_create(id_, schema)
        return obj


def get_edit_session_service(db: TenantSession = Depends(get_db)) -> EditSessionService:
    edit_session_repository = EditSessionRepository(db)
    return EditSessionService(edit_session_repository)
