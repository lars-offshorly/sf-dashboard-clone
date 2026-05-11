from pydantic import Field

from core.common.enum import ProviderEnum
from core.dto import BaseDto


class HrHubDto(BaseDto):
    type_: ProviderEnum = Field(alias="type")
