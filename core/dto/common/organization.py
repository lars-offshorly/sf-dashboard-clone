from pydantic import Field

from core.util.camelcase.camelcase import CamelModel


class Organization(CamelModel):
    id: int
    name: str
    slug: str
    schema_name: str = Field(..., regex="^[a-z][a-z0-9_]{0,62}$")

    class Config(CamelModel.Config):
        orm_mode = True
