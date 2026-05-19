from enum import Enum

from app.models import UserRole


class Permission(str, Enum):
    LIST_USERS = "list_users"
    CREATE_USER = "create_user"
    VIEW_METRICS = "view_metrics"
    UPDATE_OWN_PROFILE = "update_own_profile"
    UPDATE_ANY_PROFILE = "update_any_profile"
    DELETE_ANY_USER = "delete_any_user"
    MANAGE_SETTINGS = "manage_settings"


ROLE_PERMISSIONS: dict[UserRole, frozenset[Permission]] = {
    UserRole.admin: frozenset({
        Permission.LIST_USERS,
        Permission.CREATE_USER,
        Permission.VIEW_METRICS,
        Permission.UPDATE_OWN_PROFILE,
        Permission.UPDATE_ANY_PROFILE,
        Permission.DELETE_ANY_USER,
        Permission.MANAGE_SETTINGS,
    }),
    UserRole.manager: frozenset({
        Permission.LIST_USERS,
        Permission.VIEW_METRICS,
        Permission.UPDATE_OWN_PROFILE,
    }),
    UserRole.member: frozenset({
        Permission.UPDATE_OWN_PROFILE,
    }),
}


def has_permission(role: UserRole, permission: Permission) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, frozenset())
