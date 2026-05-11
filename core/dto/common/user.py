from typing import Dict

from core.util.camelcase.camelcase import CamelModel


class User(CamelModel):
    id: int
    is_email_confirmed: bool = False
    is_authenticated: bool = False
    token: str
    role: str
    role_permissions: Dict[str, str]
    organization_id: int
