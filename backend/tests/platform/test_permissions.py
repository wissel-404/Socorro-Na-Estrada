"""H03: RF06, RF07, RN58, RNF15."""

from itertools import product

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.contracts.platform import require_role
from app.core.errors import register_error_handling
from app.db.session import get_db
from app.models.user import User, UserRole, UserStatus

ME = "/api/v1/users/me"


@pytest.fixture
def protected(db: Session) -> TestClient:
    """Um endpoint por perfil, mais um partilhado por empresas e administradores."""
    probe = FastAPI()
    register_error_handling(probe)
    probe.dependency_overrides[get_db] = lambda: db

    def add(path: str, *roles: UserRole) -> None:
        @probe.get(path)
        def endpoint(user: User = Depends(require_role(*roles))) -> int:
            return user.id

    for role in UserRole:
        add(f"/{role.value}", role)
    add("/shared", UserRole.COMPANY, UserRole.ADMIN)
    return TestClient(probe)


@pytest.mark.parametrize(("role", "required"), product(UserRole, UserRole))
def test_only_the_right_profile_enters(protected, sign_in, role, required) -> None:
    user, headers = sign_in(role)
    response = protected.get(f"/{required.value}", headers=headers)
    if role == required:
        assert (response.status_code, response.json()) == (200, user.id)
    else:
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "forbidden"


@pytest.mark.parametrize("role", UserRole)
def test_endpoint_with_two_profiles(protected, sign_in, role) -> None:
    allowed = role in (UserRole.COMPANY, UserRole.ADMIN)
    status = protected.get("/shared", headers=sign_in(role)[1]).status_code
    assert status == (200 if allowed else 403)


def test_without_a_valid_session_is_401(protected, client, sign_in) -> None:
    user, _ = sign_in(UserRole.CLIENT)
    for headers in (
        {},
        {"Authorization": "Bearer lixo"},
        {"Authorization": "Basic YTpi"},
        {"X-User-Id": str(user.id)},  # o header provisório já não funciona
    ):
        assert protected.get("/client", headers=headers).status_code == 401
        assert client.get(ME, headers=headers).status_code == 401


def test_signed_out_and_suspended_users_are_refused(client, db, sign_in) -> None:
    _, headers = sign_in(UserRole.CLIENT)
    client.post("/api/v1/auth/logout", headers=headers)
    assert client.get(ME, headers=headers).status_code == 401

    user, headers = sign_in(UserRole.CLIENT)
    user.status = UserStatus.SUSPENDED
    db.commit()
    assert client.get(ME, headers=headers).status_code == 403


def test_require_role_needs_a_profile() -> None:
    with pytest.raises(ValueError):
        require_role()


@pytest.mark.parametrize("role", UserRole)
def test_each_user_reads_and_updates_only_the_own_profile(client, db, sign_in, role) -> None:
    other, _ = sign_in(UserRole.CLIENT)
    user, headers = sign_in(role)

    body = client.get(ME, headers=headers).json()
    assert body == {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "role": role.value,
    }

    response = client.patch(ME, headers=headers, json={"name": "  Nome Novo "})
    assert response.json() == body | {"name": "Nome Novo"}
    db.refresh(other)
    assert other.name != "Nome Novo"


@pytest.mark.parametrize(
    "change",
    [
        {},
        {"name": ""},
        {"name": None},
        {"name": "Ana", "role": "admin"},
        {"name": "Ana", "phone": "923000009"},
        {"name": "Ana", "email": "nova@exemplo.ao"},
        {"name": "Ana", "status": "active"},
    ],
)
def test_profile_refuses_other_fields(client, db, sign_in, change) -> None:
    user, headers = sign_in(UserRole.CLIENT)
    before = (user.name, user.role, user.phone, user.email)
    assert client.patch(ME, headers=headers, json=change).status_code == 422
    db.refresh(user)
    assert (user.name, user.role, user.phone, user.email) == before
