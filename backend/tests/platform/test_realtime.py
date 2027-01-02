"""H04: WebSocket (RF80)."""

from decimal import Decimal

import pytest
from fastapi import WebSocketDisconnect
from sqlalchemy.orm import Session

from app.api.v1.endpoints import realtime
from app.contracts.platform import publish
from app.core.config import settings
from app.core.events import after_commit
from app.core.realtime import _MAX_PENDING, hub
from app.models.user import UserRole
from app.services import auth_service
from tests.conftest import TestingSession

URL = "/api/v1/ws"


@pytest.fixture(autouse=True)
def _test_database(monkeypatch) -> None:
    monkeypatch.setattr(realtime, "SessionLocal", TestingSession)


def connect(ws, headers) -> None:
    ws.send_json({"type": "auth", "token": headers["Authorization"].removeprefix("Bearer ")})
    assert ws.receive_json() == {"type": "ready"}


def close_code(ws) -> int:
    with pytest.raises(WebSocketDisconnect) as closed:
        ws.receive_json()
    return closed.value.code


def created(db: Session, user, request_id: int) -> None:
    publish("RequestCreated", {"db": db, "recipients": [user.id], "request_id": request_id})


def test_notification_arrives_only_to_its_user_and_only_after_commit(client, db, sign_in) -> None:
    (a, a_headers), (b, b_headers) = sign_in(UserRole.CLIENT), sign_in(UserRole.CLIENT)
    with client.websocket_connect(URL) as ws_a, client.websocket_connect(URL) as ws_b:
        connect(ws_a, a_headers)
        connect(ws_b, b_headers)

        created(db, a, 1)
        db.rollback()
        created(db, a, 2)
        db.commit()
        created(db, b, 3)
        db.commit()

        # A primeira mensagem de cada um é a sua: nem a desfeita, nem a do outro.
        message = ws_a.receive_json()
        assert message["type"] == "notification"
        assert message["data"]["request_id"] == 2
        assert ws_b.receive_json()["data"]["request_id"] == 3

        listed = client.get("/api/v1/notifications", headers=a_headers).json()["items"]
        assert listed == [message["data"]]


def test_state_and_location_are_sent_live(client, db, sign_in) -> None:
    user, headers = sign_in(UserRole.CLIENT)
    base = {"db": db, "recipients": [user.id], "request_id": 7}
    with client.websocket_connect(URL) as ws:
        connect(ws, headers)
        publish("StateChanged", {**base, "state": "confirmed"})
        publish("LocationUpdated", {**base, "latitude": Decimal("-8.9"), "longitude": 13.2})
        db.commit()
        assert ws.receive_json() == {
            "type": "state_changed", "data": {"request_id": 7, "state": "confirmed"},
        }
        assert ws.receive_json() == {
            "type": "location_updated",
            "data": {"request_id": 7, "latitude": -8.9, "longitude": 13.2},
        }
    assert client.get("/api/v1/notifications", headers=headers).json()["items"] == []


@pytest.mark.parametrize(
    "first",
    ["", "olá", "[]", "{}", '{"type": "auth"}', '{"type": "auth", "token": 1}',
     '{"type": "auth", "token": "falso"}'],
)
def test_bad_first_message_is_refused(client, first) -> None:
    with client.websocket_connect(URL) as ws:
        ws.send_text(first)
        assert close_code(ws) == 4401


def test_binary_first_message_is_refused(client) -> None:
    with client.websocket_connect(URL) as ws:
        ws.send_bytes(b"\xff")
        assert close_code(ws) == 4401


def test_silent_connection_is_closed(client, monkeypatch) -> None:
    monkeypatch.setattr(realtime, "_AUTH_SECONDS", 0.05)
    with client.websocket_connect(URL) as ws:
        assert close_code(ws) == 4401


def test_disabled_profile_is_refused(client, sign_in, monkeypatch) -> None:
    _, headers = sign_in(UserRole.CLIENT)
    monkeypatch.setattr(settings, "enabled_areas", ["employee"])
    with client.websocket_connect(URL) as ws:
        ws.send_json({"type": "auth", "token": headers["Authorization"][7:]})
        assert close_code(ws) == 4403


def test_logout_closes_only_that_device(client, db, sign_in) -> None:
    user, headers = sign_in(UserRole.CLIENT)
    other = auth_service.login(
        db, auth_service.LoginRequest(identifier=user.email, password="palavra-passe")
    )
    with client.websocket_connect(URL) as ws, client.websocket_connect(URL) as ws_other:
        connect(ws, headers)
        connect(ws_other, {"Authorization": f"Bearer {other.access_token}"})
        client.post("/api/v1/auth/logout", headers=headers)
        assert close_code(ws) == 4401
        created(db, user, 1)
        db.commit()
        assert ws_other.receive_json()["data"]["request_id"] == 1


def test_revoking_sessions_closes_the_channel(client, db, sign_in) -> None:
    user, headers = sign_in(UserRole.CLIENT)
    with client.websocket_connect(URL) as ws:
        connect(ws, headers)
        auth_service.revoke_user_sessions(db, user.id)
        db.commit()
        assert close_code(ws) == 4401


def test_channel_ends_with_the_session(client, sign_in, monkeypatch) -> None:
    _, headers = sign_in(UserRole.CLIENT)
    monkeypatch.setattr(auth_service, "seconds_left", lambda session: 0.05)
    with client.websocket_connect(URL) as ws:
        connect(ws, headers)
        assert close_code(ws) == 4401


def test_client_that_leaves_is_forgotten(client, db, sign_in) -> None:
    user, headers = sign_in(UserRole.CLIENT)
    with client.websocket_connect(URL) as ws:
        connect(ws, headers)
        assert len(hub.of_user(user.id)) == 1
    assert hub.of_user(user.id) == []
    created(db, user, 1)
    db.commit()


def test_client_that_does_not_read_is_dropped(client, sign_in, monkeypatch) -> None:
    async def stuck(*_: object) -> None:
        await realtime.asyncio.sleep(60)

    monkeypatch.setattr(realtime, "_send_pending", stuck)
    user, headers = sign_in(UserRole.CLIENT)
    with client.websocket_connect(URL) as ws:
        connect(ws, headers)
        for _ in range(_MAX_PENDING + 1):
            hub.send(user.id, {"type": "x"})
        assert close_code(ws) == 1013


def test_after_commit_respects_savepoints(db) -> None:
    calls: list[str] = []
    db.connection()
    after_commit(db, lambda: calls.append("fora"))
    with db.begin_nested():
        after_commit(db, lambda: calls.append("dentro"))
    savepoint = db.begin_nested()
    after_commit(db, lambda: calls.append("desfeito"))
    savepoint.rollback()
    assert calls == []
    db.commit()
    assert calls == ["fora", "dentro"]
    db.commit()
    assert calls == ["fora", "dentro"]


def test_after_commit_error_does_not_reach_the_caller(db) -> None:
    calls: list[int] = []
    after_commit(db, lambda: 1 / 0)
    after_commit(db, lambda: calls.append(1))
    db.connection()
    db.commit()
    assert calls == [1]
