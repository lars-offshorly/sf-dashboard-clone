from typing import List

from core.dto import BaseDto


class AutoAcceptResponseDto(BaseDto):
    user_id: int
    auto_accept_all: bool
    accept_from: List
