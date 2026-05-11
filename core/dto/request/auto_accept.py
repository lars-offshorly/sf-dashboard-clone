from typing import List, Optional

from pydantic import validator

from core.dto import BaseDto


class AutoAcceptDto(BaseDto):
    user_id: int
    auto_accept_all: Optional[bool]
    accept_from: Optional[List]

    @validator("auto_accept_all")
    def validate_fields(cls, auto_accept_all, values):
        if auto_accept_all is None and values.get("accept_from") is None:
            raise ValueError(
                'At least one of "auto_accept_all" or "accept_from" must be provided.'
            )
        return auto_accept_all


class UpdateAutoAcceptDto(BaseDto):
    auto_accept_all: Optional[bool]
    accept_from: Optional[List]
    auto_accept_remove: Optional[List]
