"""H04: avisos no telemóvel pela Expo (RF80)."""

from datetime import UTC, datetime, timedelta

import httpx
import pytest
from sqlalchemy import select, update

from app.contracts.platform import publish
from app.models.notification import Notification
from app.models.push_token import PushToken
from app.models.user import UserRole, UserStatus
from app.services import auth_service, push_service

URL = "/api/v1/notifications/push-token"
PHONE = "ExponentPushToken[telemovel-1]"
OTHER_PHONE = "ExponentPushToken[telemovel-2]"
GONE = {"status": "error", "message": "x", "details": {"error": "DeviceNotRegistered"}}


class Expo:
    """Faz de Expo: guarda os pedidos e responde com o que o teste mandar."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, object]] = []
        self.answers: list[object] = []
        self.headers: dict = {}

    def post(self, url, *, json, headers, timeout):
        self.calls.append((url.rsplit("/", 1)[1], json))
        self.headers = headers
        answer = self.answers.pop(0) if self.answers else None
        if isinstance(answer, Exception):
            raise answer
        if isinstance(answer, int):
            return httpx.Response(answer, json={"errors": []})
        if answer is None:
            answer = [{"status": "ok", "id": f"ticket-{i}"} for i, _ in enumerate(json)]
        return httpx.Response(200, json={"data": answer})

    @property
    def sent_to(self) -> list[str]:
        return [m["to"] for path, body in self.calls if path == "send" for m in body]


@pytest.fixture
def expo(monkeypatch) -> Expo:
    fake = Expo()
    monkeypatch.setattr(push_service.httpx, "post", fake.post)
    monkeypatch.setattr(push_service.time, "sleep", lambda _: None)
    return fake


@pytest.fixture
def notify(db, push_jobs):
    def run(*users) -> None:
        publish("RequestCreated", {"db": db, "recipients": [u.id for u in users], "request_id": 7})
        db.commit()
        while push_jobs:
            push_jobs.pop(0)()
        db.expire_all()

    return run


def register(client, headers, token=PHONE) -> None:
    assert client.post(URL, headers=headers, json={"token": token}).status_code == 204


def tokens(db) -> list[str]:
    return list(db.scalars(select(PushToken.token).order_by(PushToken.id)))


def test_push_goes_only_to_the_phone_of_the_recipient(client, sign_in, expo, notify) -> None:
    (a, a_headers), (_, b_headers) = sign_in(UserRole.CLIENT), sign_in(UserRole.CLIENT)
    register(client, a_headers)
    register(client, b_headers, OTHER_PHONE)
    notify(a)
    [(path, [message])] = expo.calls
    assert path == "send"
    assert message["to"] == PHONE
    assert message["title"] == "Pedido registado"
    assert message["data"]["request_id"] == 7
    assert "Authorization" not in expo.headers


def test_cancelled_operation_sends_nothing(client, db, sign_in, push_jobs) -> None:
    user, headers = sign_in(UserRole.CLIENT)
    register(client, headers)
    publish("RequestCreated", {"db": db, "recipients": [user.id], "request_id": 7})
    db.rollback()
    db.commit()
    assert push_jobs == []


def test_phone_follows_the_last_session(client, db, sign_in, expo, notify) -> None:
    (a, a_headers), (b, b_headers) = sign_in(UserRole.CLIENT), sign_in(UserRole.CLIENT)
    register(client, a_headers)
    register(client, a_headers)
    register(client, b_headers)
    assert tokens(db) == [PHONE]
    notify(a)
    assert expo.sent_to == []
    notify(b)
    assert expo.sent_to == [PHONE]

    register(client, b_headers, OTHER_PHONE)
    assert tokens(db) == [OTHER_PHONE]


def test_no_push_after_logout_revocation_removal_or_suspension(
    client, db, sign_in, expo, notify
) -> None:
    users = []
    for number in range(4):
        user, headers = sign_in(UserRole.CLIENT)
        register(client, headers, f"ExponentPushToken[{number}]")
        users.append((user, headers))
    client.post("/api/v1/auth/logout", headers=users[0][1])
    auth_service.revoke_user_sessions(db, users[1][0].id)
    assert client.delete(URL, headers=users[2][1]).status_code == 204
    users[3][0].status = UserStatus.SUSPENDED
    db.commit()
    notify(*(user for user, _ in users))
    assert expo.calls == []


@pytest.mark.parametrize("token", ["", "abc", "ExponentPushToken[]", "ExponentPushToken[a b]",
                                   "ExponentPushToken[" + "a" * 300 + "]"])
def test_invalid_token_is_refused(client, sign_in, token) -> None:
    _, headers = sign_in(UserRole.CLIENT)
    assert client.post(URL, headers=headers, json={"token": token}).status_code == 422


def test_needs_a_session(client) -> None:
    assert client.post(URL, json={"token": PHONE}).status_code == 401
    assert client.delete(URL).status_code == 401


@pytest.mark.parametrize(
    ("answers", "attempts"),
    [
        ([httpx.ConnectError("x"), 503, 429], 3),
        ([400], 1),
        ([httpx.ReadTimeout("x")], 2),
    ],
)
def test_failures_are_logged_and_keep_the_notification(
    client, db, sign_in, expo, notify, caplog, answers, attempts
) -> None:
    user, headers = sign_in(UserRole.CLIENT)
    register(client, headers)
    expo.answers = answers
    push_service.logger.addHandler(caplog.handler)
    try:
        notify(user)
    finally:
        push_service.logger.removeHandler(caplog.handler)
    assert len(expo.calls) == attempts
    assert len(db.scalars(select(Notification)).all()) == 1
    assert tokens(db) == [PHONE]
    assert ("expo send falhou" in caplog.text) == (attempts != 2)
    assert PHONE not in caplog.text


def test_unregistered_phone_in_the_ticket_is_deleted(client, db, sign_in, expo, notify) -> None:
    (a, a_headers), (b, b_headers) = sign_in(UserRole.CLIENT), sign_in(UserRole.CLIENT)
    register(client, a_headers)
    register(client, b_headers, OTHER_PHONE)
    expo.answers = [[GONE, {"status": "ok", "id": "t"}]]
    notify(a, b)
    assert tokens(db) == [OTHER_PHONE]


@pytest.mark.parametrize(
    ("minutes", "receipts", "kept", "pending"),
    [
        (5, None, True, True),  # cedo de mais: nem pergunta
        (20, {"ticket-0": {"status": "ok"}}, True, False),
        (20, {"ticket-0": GONE}, False, False),
        (20, {"ticket-0": {"status": "error", "message": "x"}}, True, False),
        (20, {}, True, True),
        (25 * 60, {}, True, False),
        (20, 503, True, True),
    ],
)
def test_receipts(client, db, sign_in, expo, notify, minutes, receipts, kept, pending) -> None:
    user, headers = sign_in(UserRole.CLIENT)
    register(client, headers)
    notify(user)
    db.execute(update(PushToken).values(ticket_at=datetime.now(UTC) - timedelta(minutes=minutes)))
    db.commit()
    expo.calls.clear()
    expo.answers = [receipts] * 3

    push_service.check_receipts(db)
    db.commit()
    assert bool(expo.calls) == (minutes > 15)
    if expo.calls:
        assert expo.calls[0] == ("getReceipts", {"ids": ["ticket-0"]})
    assert tokens(db) == ([PHONE] if kept else [])
    if kept:
        assert (db.scalar(select(PushToken.ticket_id)) is not None) == pending


def test_more_than_100_messages_are_split(client, db, sign_in, expo) -> None:
    user, headers = sign_in(UserRole.CLIENT)
    register(client, headers)
    push_service._deliver([push_service.Push(user.id, "t", "b", {})] * 150)
    assert [len(body) for _, body in expo.calls] == [100, 50]
