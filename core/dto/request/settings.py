from typing import Optional, Any

from core.dto import BaseDto


class SettingsRequestDto(BaseDto):
    name: str
    value: dict[str, Any]


class UpdateSettingsDto(BaseDto):
    name: Optional[str] = None
    value: Optional[dict[str, Any]] = None
