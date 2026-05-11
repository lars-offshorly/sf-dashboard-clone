from fastapi import Depends

from core.dto.request.user_settings import UserSettingsRequestDto
from core.models.commons.database import get_db
from core.repository.user_settings import UserSettingsRepository
from core.services.base_service import BaseService


class UserSettingsService(BaseService):
    def __init__(self, user_settings_repository: UserSettingsRepository):
        self.user_settings_repository = user_settings_repository
        super().__init__(user_settings_repository)

    def create(self, user_id):
        return self.add(UserSettingsRequestDto(user_id=user_id))

    def get_or_create(self, user_id):
        user_settings = self.user_settings_repository.filter_by_dict(
            {"user_id": user_id}
        ).first()
        if user_settings:
            return user_settings
        else:
            return self.create(user_id)


def get_user_settings_service(db=Depends(get_db)):
    user_settings_repository = UserSettingsRepository(db)
    return UserSettingsService(user_settings_repository=user_settings_repository)
