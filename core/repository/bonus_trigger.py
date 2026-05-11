from core.models.bonus_trigger import BonusTrigger
from core.repository.base_repository import BaseRepository


class BonusTriggerRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, BonusTrigger)
