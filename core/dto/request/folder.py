from typing import Optional

from pydantic import Field, root_validator

from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, FindBase
from core.exceptions import ValidationError
from core.util.camelcase.humps import decamelize


class FolderRequestDto(BaseDto):
    name: str = Field(max_length=200, regex=r"^[a-zA-Z0-9 ]+$")
    color: str
    position: Optional[int] = Field(hidden_from_schema=True, gt=0)


class UpdateFolderDto(BaseDto):
    name: Optional[str] = Field(max_length=200, regex=r"^[a-zA-Z0-9 ]+$")
    color: Optional[str]
    position: Optional[int] = Field(gt=0)


class FilterFolderDto(AbstractBaseDto, FindBase):
    ordering: Optional[str]
    name: Optional[str]
    user_id: Optional[int]

    @root_validator()
    def validate_ordering_module(cls, values):
        ordering = decamelize(values.get("ordering"))
        if ordering and ordering not in {"name", "-name", "created_at", "-created_at"}:
            raise ValidationError(detail="Wrong ordering attribute given.")
        ordering = ordering if ordering else "position"
        values["ordering"] = ordering
        return values
