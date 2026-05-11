from typing import Dict

from fastapi import APIRouter, Depends

from core.commands.templates import migrate
from core.dto.common.user import User
from core.security.permissions import has_admin_role

router = APIRouter(tags=["migrate"])


@router.get("/migrate/")
def migrate_db(
    user: User = Depends(has_admin_role),
) -> Dict[str, str]:  # type: ignore
    try:
        migrate()
    except Exception as e:
        return {"message": str(e)}
    return {"message": "Data migration finished."}
