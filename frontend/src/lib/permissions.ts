export type UserRole = "admin" | "manager" | "member"

type Permission =
  | "list_users"
  | "create_user"
  | "view_metrics"
  | "update_own_profile"
  | "update_any_profile"
  | "delete_any_user"
  | "manage_settings"

const ROLE_PERMISSIONS: Record<UserRole, Permission[]> = {
  admin: [
    "list_users",
    "create_user",
    "view_metrics",
    "update_own_profile",
    "update_any_profile",
    "delete_any_user",
    "manage_settings",
  ],
  manager: ["list_users", "view_metrics", "update_own_profile"],
  member: ["update_own_profile"],
}

export function hasPermission(
  role: UserRole | null | undefined,
  permission: Permission,
): boolean {
  if (!role) return false
  return ROLE_PERMISSIONS[role].includes(permission)
}
