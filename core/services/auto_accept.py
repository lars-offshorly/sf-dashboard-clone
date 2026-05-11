from fastapi import Depends

from core.exceptions import ValidationError
from core.models.commons.database import get_db
from core.repository import AutoAcceptRepository
from core.services.base_service import BaseService


class AutoAcceptService(BaseService):
    def __init__(self, auto_accept_repository: AutoAcceptRepository):
        self.auto_accept_repository = auto_accept_repository
        super().__init__(auto_accept_repository)

    def get_by_user_id(self, user_id):
        auto_accept_settings = self.auto_accept_repository.filter_by_dict(
            {"user_id": user_id}
        )
        if auto_accept_settings.all():
            return auto_accept_settings.first()

    def update(self, user_id, schema):
        auto_accept = self.get_by_user_id(user_id)
        if schema.accept_from:
            if set(auto_accept.accept_from).isdisjoint(set(schema.accept_from)):
                schema.accept_from = list(
                    set(auto_accept.accept_from).union(set(schema.accept_from))
                )
            else:
                raise ValidationError(detail="Add users array contains wrong values.")
        if schema.auto_accept_remove:
            if set(schema.accept_from).issubset(set(auto_accept.accept_from)):
                schema.accept_from = list(
                    set(auto_accept.accept_from).difference(schema.auto_accept_remove)
                )
                schema.auto_accept_remove = None
            else:
                raise ValidationError(
                    detail="Remove users array contains wrong values."
                )
        return self.patch(auto_accept.id, schema)


def get_auto_accept_service(db=Depends(get_db)):
    auto_accept_repository = AutoAcceptRepository(db)
    return AutoAcceptService(auto_accept_repository=auto_accept_repository)
