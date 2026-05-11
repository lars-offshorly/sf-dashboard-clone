from typing import Optional

from core.dto import BaseDto
from core.dto.base.dto import AbstractBaseDto, DataMigrationMixin, FindBase


class CategoryRequestDto(BaseDto):
    name: str


class UpdateCategoryDto(BaseDto):
    name: Optional[str]


class FilterCategoryDto(AbstractBaseDto, FindBase):
    name: Optional[str]


class CategoryForDataMigrationDto(CategoryRequestDto, DataMigrationMixin):
    pass
