from typing import Any, Generic, Optional, Sequence, TypeVar

from fastapi_pagination.bases import AbstractPage
from fastapi_pagination.types import GreaterEqualZero
from pydantic import Field, validator

from core.dto.base.dto import AbstractBaseDto

T = TypeVar("T")


class PageDto(AbstractBaseDto):
    next_: Optional[int] = Field(alias="next", default=None)
    previous: Optional[int] = None
    current: int = Field(default=1)
    num_pages: int = Field(default=1)
    per_page: int = Field(default=50)


class BaseResponse(AbstractPage[T]):
    @classmethod
    def create(cls, **kwargs: Any):
        pass


class PaginatedResponse(BaseResponse):
    count: GreaterEqualZero = 1
    pages: PageDto
    results: Sequence[T]  # type: ignore
