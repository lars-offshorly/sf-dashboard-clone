from typing import Dict, List

from core.dto.common.user import User
from core.util.constants import DASHBOARD_TEMPLATE_UID_PERMISSIONS_MAP


def has_dashboard_permissions(user_permissions: Dict[str, str], uid: str) -> bool:
    """Check if user has required permissions"""
    if uid in DASHBOARD_TEMPLATE_UID_PERMISSIONS_MAP:
        instance = DASHBOARD_TEMPLATE_UID_PERMISSIONS_MAP[uid].instance
        intent = DASHBOARD_TEMPLATE_UID_PERMISSIONS_MAP[uid].intent
        scope = DASHBOARD_TEMPLATE_UID_PERMISSIONS_MAP[uid].scope
        if (
            f"{intent} {instance}" not in user_permissions
            or scope
            and user_permissions[f"{intent} {instance}"] != scope
        ):
            return False
    return True


def get_user_permissions(user: User) -> List[str]:
    def collect_permission(permission, scope):
        intent, _, instance = permission.partition(" ")
        return f"{intent} {scope} {instance}"

    return list(collect_permission(p, s) for p, s in user.role_permissions.items())
