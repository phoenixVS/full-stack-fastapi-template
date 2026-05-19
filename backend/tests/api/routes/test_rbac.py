import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app import crud
from app.core.config import settings
from app.core.permissions import Permission, has_permission
from app.models import UserCreate, UserRole
from tests.utils.user import user_authentication_headers
from tests.utils.utils import random_email, random_lower_string


def test_permission_matrix_matches_documented_design() -> None:
    for permission in Permission:
        assert has_permission(UserRole.admin, permission), (
            f"admin should have {permission}"
        )

    granted_to_manager = {
        Permission.LIST_USERS,
        Permission.VIEW_METRICS,
        Permission.UPDATE_OWN_PROFILE,
    }
    for permission in Permission:
        expected = permission in granted_to_manager
        assert has_permission(UserRole.manager, permission) == expected, (
            f"manager permission mismatch on {permission}"
        )

    for permission in Permission:
        expected = permission == Permission.UPDATE_OWN_PROFILE
        assert has_permission(UserRole.member, permission) == expected, (
            f"member permission mismatch on {permission}"
        )


@pytest.fixture
def manager_token_headers(client: TestClient, db: Session) -> dict[str, str]:
    email = random_email()
    password = random_lower_string()
    crud.create_user(
        session=db,
        user_create=UserCreate(email=email, password=password, role=UserRole.manager),
    )
    return user_authentication_headers(client=client, email=email, password=password)


def test_manager_has_read_access_but_cannot_create_users(
    client: TestClient,
    manager_token_headers: dict[str, str],
) -> None:
    list_response = client.get(
        f"{settings.API_V1_STR}/users/",
        headers=manager_token_headers,
    )
    assert list_response.status_code == 200

    metrics_response = client.get(
        f"{settings.API_V1_STR}/metrics/summary",
        headers=manager_token_headers,
    )
    assert metrics_response.status_code == 200

    create_response = client.post(
        f"{settings.API_V1_STR}/users/",
        headers=manager_token_headers,
        json={"email": random_email(), "password": random_lower_string()},
    )
    assert create_response.status_code == 403


def test_member_is_denied_all_privileged_endpoints(
    client: TestClient,
    normal_user_token_headers: dict[str, str],
) -> None:
    privileged_endpoints = [
        ("GET", f"{settings.API_V1_STR}/users/"),
        ("GET", f"{settings.API_V1_STR}/metrics/summary"),
        ("POST", f"{settings.API_V1_STR}/users/"),
    ]

    for method, url in privileged_endpoints:
        response = client.request(method, url, headers=normal_user_token_headers)
        assert response.status_code == 403, (
            f"member should be denied {method} {url} — got {response.status_code}"
        )
