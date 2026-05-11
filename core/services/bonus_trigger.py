from fastapi import Depends
from sqlalchemy.orm import Session

from core.dto.request.bonus_trigger import UpdateBonusTriggerDto
from core.models.commons.database import get_db
from core.models.widget_activity import WidgetActivityTypes
from core.repository import WidgetRepository
from core.repository.bonus_trigger import BonusTriggerRepository
from core.repository.widget_activity import WidgetActivityRepository
from core.services import BaseService
from core.util.tenant_utils import TenantSession
from core.util.utils import requires_patch


class BonusTriggerService(BaseService):
    def __init__(
        self,
        bonus_trigger_repository: BonusTriggerRepository,
        widget_repository: WidgetRepository,
        widget_activity_repository: WidgetActivityRepository,
    ):
        self.bonus_trigger_repository = bonus_trigger_repository
        self.widget_repository = widget_repository
        self.widget_activity_repository = widget_activity_repository
        super().__init__(bonus_trigger_repository)

    def create_bonus_trigger(self, schema):
        bonus_trigger = super().add(schema)
        self.widget_activity_repository.create(
            self.widget_activity_repository.create_bonus_trigger_activity_schema(
                bonus_trigger=bonus_trigger,
                actor_id=schema.created_by,
                activity_type=WidgetActivityTypes.bonus_trigger_added,
            )
        )
        return bonus_trigger

    def update_bonus_trigger(self, id_, schema):
        old_bonus_trigger = self.bonus_trigger_repository.read_by_id(id_)
        old_bonus_trigger_dict = UpdateBonusTriggerDto.from_orm(
            old_bonus_trigger
        ).dict()
        new_bonus_trigger_dict = schema.dict()
        if requires_patch(old_bonus_trigger_dict, new_bonus_trigger_dict):
            new_bonus_trigger = self.bonus_trigger_repository.update(id_, schema)
            self.widget_activity_repository.create(
                self.widget_activity_repository.create_bonus_trigger_activity_schema(
                    bonus_trigger=new_bonus_trigger,
                    actor_id=schema.updated_by,
                    activity_type=WidgetActivityTypes.bonus_trigger_edited,
                )
            )
            return new_bonus_trigger
        return old_bonus_trigger

    def delete_bonus_trigger(self, id_, user_id):
        bonus_trigger = self.bonus_trigger_repository.read_by_id(id_)
        self.widget_activity_repository.create(
            self.widget_activity_repository.create_bonus_trigger_activity_schema(
                bonus_trigger=bonus_trigger,
                actor_id=user_id,
                activity_type=WidgetActivityTypes.bonus_trigger_deleted,
            )
        )
        return self.bonus_trigger_repository.delete_by_id(id_)


def get_bonus_trigger_service(
    session: TenantSession = Depends(get_db),
) -> BonusTriggerService:
    bonus_trigger_repository = BonusTriggerRepository(session)
    widget_repository = WidgetRepository(session)
    widget_activity_repository = WidgetActivityRepository(session)
    return BonusTriggerService(
        bonus_trigger_repository, widget_repository, widget_activity_repository
    )
