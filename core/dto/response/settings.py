from typing import Any

from core.dto import AbstractBaseDto


class SettingsResponseDto(AbstractBaseDto):
    id: int
    name: str
    value: dict[str, Any] | None = None
