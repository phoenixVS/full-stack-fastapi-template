# Role-Based Access Control (RBAC)

## Roles

| Role | Description |
|------|-------------|
| `admin` | Full access to user management and application settings |
| `manager` | Can list users and view metrics, but cannot change global settings or create/modify users |
| `member` | Can only access their own profile and basic app features |

New users who register via the public signup endpoint are assigned the `member` role by default. The first superuser (seeded via `FIRST_SUPERUSER` env var) is assigned `admin`.

---

## Permission Matrix

| Action | admin | manager | member |
|--------|:-----:|:-------:|:------:|
| List all users | ✓ | ✓ | ✗ |
| Create user | ✓ | ✗ | ✗ |
| View metrics | ✓ | ✓ | ✗ |
| Update own profile | ✓ | ✓ | ✓ |
| Update any profile | ✓ | ✗ | ✗ |
| Delete any user | ✓ | ✗ | ✗ |
| Manage settings | ✓ | ✗ | ✗ |

---

## Protected Endpoints

| Endpoint | Method | Required Permission |
|----------|--------|---------------------|
| `/api/v1/users/` | GET | `list_users` |
| `/api/v1/users/` | POST | `create_user` |
| `/api/v1/users/me` | GET | Authenticated |
| `/api/v1/users/me` | PATCH | Authenticated |
| `/api/v1/users/me/password` | PATCH | Authenticated |
| `/api/v1/users/me` | DELETE | Authenticated (non-admin only) |
| `/api/v1/users/{id}` | GET | Self or `update_any_profile` |
| `/api/v1/users/{id}` | PATCH | `update_any_profile` |
| `/api/v1/users/{id}` | DELETE | `delete_any_user` |
| `/api/v1/metrics/summary` | GET | `view_metrics` |
| `/api/v1/password-recovery-html-content/{email}` | POST | `manage_settings` |

---

## Implementation

### Backend

Permissions are defined in `backend/app/core/permissions.py` as a `Permission` enum with a `ROLE_PERMISSIONS` mapping:

```python
ROLE_PERMISSIONS: dict[UserRole, frozenset[Permission]] = {
    UserRole.admin: frozenset({Permission.LIST_USERS, Permission.CREATE_USER, ...}),
    UserRole.manager: frozenset({Permission.LIST_USERS, Permission.VIEW_METRICS, ...}),
    UserRole.member: frozenset({Permission.UPDATE_OWN_PROFILE}),
}
```

Routes are protected via the `require_permission(permission)` FastAPI dependency in `backend/app/api/deps.py`:

```python
@router.get("/", dependencies=[Depends(require_permission(Permission.LIST_USERS))])
def read_users(...):
    ...
```

**Adding a new permission:** add it to the `Permission` enum, assign it to the appropriate roles in `ROLE_PERMISSIONS`, then use it in the desired route. No other files need changing.

### Frontend

Permissions are mirrored in `frontend/src/lib/permissions.ts`. UI elements are conditionally rendered using `hasPermission(user.role, permission)`:

```typescript
const canCreateUser = hasPermission(currentUser?.role, "create_user")
// ...
{canCreateUser && <AddUser />}
```

Route access is enforced in each route's `beforeLoad`:

```typescript
beforeLoad: async () => {
  const user = await UsersService.readUserMe()
  if (!hasPermission(user.role as UserRole, "list_users")) {
    throw redirect({ to: "/" })
  }
}
```

### Database Migration

The `is_superuser` boolean column is replaced by a `role` enum column (`admin | manager | member`). The migration `3e454b96a8f4` handles this, including migrating existing superusers to the `admin` role.

To apply:
```bash
cd backend && alembic upgrade head
```
