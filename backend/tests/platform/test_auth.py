"""H02: RF01, RF02, RF03, RN01, RN02, RNF01, RNF03."""

from datetime import timedelta

import jwt
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, settings
from app.core.errors import AppError
from app.models.session import UserSession
from app.models.user import User, UserStatus
from app.services import auth_service

ACCOUNT = {
    "name": "Ana Silva",
    "email": "Ana@Exemplo.ao",
    "phone": "923 000 001",
    "password": "segredo-123",
    "role": "client",
}


@pytest.fixture
def account(client: TestClient) -> dict:
    response = client.post("/api/v1/auth/register", json=ACCOUNT)
    assert response.status_code == 201, response.text
    return response.json()


def login(client: TestClient, identifier: str = "ana@exemplo.ao", password: str = "segredo-123"):
    return client.post(
        "/api/v1/auth/login", json={"identifier": identifier, "password": password}
    )


def refresh(client: TestClient, token: str):
    return client.post("/api/v1/auth/refresh", json={"refresh_token": token})


def logout(client: TestClient, token: str):
    return client.post(
        "/api/v1/auth/logout", headers={"Authorization": f"Bearer {token}"}
    )


def advance(monkeypatch: pytest.MonkeyPatch, **time) -> None:
    now = auth_service._now() + timedelta(**time)
    monkeypatch.setattr(auth_service, "_now", lambda: now)


@pytest.mark.parametrize("role", ["client", "company", "employee"])
def test_register_each_profile(client: TestClient, role: str) -> None:
    response = client.post("/api/v1/auth/register", json=ACCOUNT | {"role": role})
    assert response.status_code == 201
    body = response.json()
    assert body["role"] == role
    assert body["email"] == "ana@exemplo.ao"
    assert body["phone"] == "+244923000001"
    assert "password" not in response.text


@pytest.mark.parametrize(
    "change",
    [
        {"role": "admin"},
        {"password": "curta"},
        {"phone": "12345"},
        {"phone": "+244123456789"},
        {"email": "sem-arroba"},
        {"name": " "},
    ],
)
def test_register_refuses_invalid_data(client: TestClient, change: dict) -> None:
    assert client.post("/api/v1/auth/register", json=ACCOUNT | change).status_code == 422


@pytest.mark.parametrize(
    "change",
    [
        {"phone": "923000002", "email": "ANA@exemplo.ao"},
        {"email": "outra@exemplo.ao", "phone": "00244 923-000-001"},
    ],
)
def test_email_and_phone_are_unique(client: TestClient, account: dict, change: dict) -> None:
    response = client.post("/api/v1/auth/register", json=ACCOUNT | change)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "account_exists"


def test_password_and_refresh_token_are_not_stored(
    client: TestClient, account: dict, db: Session
) -> None:
    token = login(client).json()["refresh_token"]
    user = db.scalar(select(User))
    session = db.scalar(select(UserSession))
    assert user.password_hash.startswith("$argon2id$")
    assert token.split(".")[1] not in (session.refresh_hash, session.previous_hash)


@pytest.mark.parametrize("identifier", ["ANA@exemplo.ao", "923000001", "+244 923 000 001"])
def test_login_by_email_or_phone(client: TestClient, account: dict, identifier: str) -> None:
    assert login(client, identifier).status_code == 200


def test_login_failure_does_not_say_which_part_is_wrong(
    client: TestClient, account: dict
) -> None:
    wrong_password = login(client, password="errada-123")
    unknown = login(client, "ninguem@exemplo.ao")
    assert wrong_password.status_code == unknown.status_code == 401
    assert wrong_password.json() == unknown.json()


def test_logout_ends_only_this_session(client: TestClient, account: dict, db: Session) -> None:
    phone, tablet = login(client).json(), login(client).json()

    assert logout(client, phone["access_token"]).status_code == 204
    with pytest.raises(AppError) as error:
        auth_service.authenticate(db, phone["access_token"])
    assert error.value.status_code == 401
    assert refresh(client, phone["refresh_token"]).status_code == 401

    assert auth_service.authenticate(db, tablet["access_token"])[0].id == account["id"]


def test_expired_access_token_is_refused_and_can_be_renewed(
    client: TestClient, account: dict, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "access_token_minutes", -1)
    tokens = login(client).json()
    assert logout(client, tokens["access_token"]).status_code == 401

    monkeypatch.setattr(settings, "access_token_minutes", 15)
    renewed = refresh(client, tokens["refresh_token"]).json()
    assert logout(client, renewed["access_token"]).status_code == 204


def test_expired_session_is_refused(
    client: TestClient, account: dict, db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    tokens = login(client).json()
    advance(monkeypatch, days=settings.session_days, seconds=1)
    assert refresh(client, tokens["refresh_token"]).status_code == 401
    with pytest.raises(AppError):
        auth_service.authenticate(db, tokens["access_token"])


def test_retry_after_a_lost_answer_is_accepted(client: TestClient, account: dict) -> None:
    first = login(client).json()["refresh_token"]
    assert refresh(client, first).status_code == 200
    again = refresh(client, first)
    assert again.status_code == 200
    assert refresh(client, again.json()["refresh_token"]).status_code == 200


def test_reusing_an_old_refresh_token_ends_the_session(
    client: TestClient, account: dict, monkeypatch: pytest.MonkeyPatch
) -> None:
    stolen = login(client).json()["refresh_token"]
    current = refresh(client, stolen).json()
    advance(monkeypatch, minutes=5)
    assert refresh(client, stolen).status_code == 401
    assert refresh(client, current["refresh_token"]).status_code == 401
    assert logout(client, current["access_token"]).status_code == 401


def test_suspended_account_is_blocked(client: TestClient, account: dict, db: Session) -> None:
    tokens = login(client).json()
    db.scalar(select(User)).status = UserStatus.SUSPENDED
    db.commit()
    assert login(client).status_code == 403
    assert refresh(client, tokens["refresh_token"]).status_code == 403
    assert logout(client, tokens["access_token"]).status_code == 403
    assert login(client, password="errada-123").status_code == 401


def test_revoke_all_sessions_except_one(client: TestClient, account: dict, db: Session) -> None:
    first, second = login(client).json(), login(client).json()
    kept = auth_service.authenticate(db, second["access_token"])[1].id
    auth_service.revoke_user_sessions(db, account["id"], keep=kept)
    db.commit()
    assert refresh(client, first["refresh_token"]).status_code == 401
    assert refresh(client, second["refresh_token"]).status_code == 200


def test_forged_tokens_are_refused(client: TestClient, account: dict) -> None:
    token = login(client).json()["access_token"]
    claims = jwt.decode(token, options={"verify_signature": False})
    other_key = jwt.encode(claims, "x" * 40, algorithm="HS256")
    unsigned = jwt.encode(claims, None, algorithm="none")
    for forged in (other_key, unsigned, "lixo"):
        assert logout(client, forged).status_code == 401
    assert client.post("/api/v1/auth/logout").status_code == 401
    for forged in ("lixo", "", "a.b"):
        assert refresh(client, forged).status_code == 401


def test_default_secret_key_is_refused_outside_development() -> None:
    with pytest.raises(ValidationError):
        Settings(app_env="production", secret_key="change_me_only_for_local_development")
    Settings(app_env="production", secret_key="k" * 32)
