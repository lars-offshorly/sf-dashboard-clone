from core.models import Organization
from core.repository.base_repository import BaseRepository


class OrganizationRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, Organization)
