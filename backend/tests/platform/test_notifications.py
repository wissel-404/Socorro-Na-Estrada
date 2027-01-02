"""H04: RF80."""

import pytest
from sqlalchemy import select

from app.contracts.platform import publish
from app.models.notification import Notification
from app.models.user import UserRole

URL = "/api/v1/notifications"


def titles(db) -> list[str]:
    return list(db.scalars(select(Notification.title).order_by(Notification.id)))


@pytest.mark.parametrize(
    ("event", "fields", "title", "in_body"),
    [
        ("RequestCreated", {"request_id": 7}, "Pedido registado", "n.º 7"),
        ("AssignmentOffered", {"request_id": 7}, "Novo pedido para si", "n.º 7"),
        ("StateChanged", {"request_id": 7, "state": "on_the_way"}, "Funcionário a caminho", "n.º 7"),
        ("StateChanged", {"request_id": 7, "state": "paid"}, "Pagamento confirmado", "n.º 7"),
        ("StateChanged", {"request_id": 7, "state": "novo"}, "Pedido actualizado", "n.º 7"),
        ("QuoteSubmitted", {"request_id": 7}, "Orçamento para aprovar", "n.º 7"),
        ("QuoteDecided", {"request_id": 7, "accepted": True}, "Orçamento aceite", "n.º 7"),
        ("QuoteDecided", {"request_id": 7, "accepted": False}, "Orçamento rejeitado", "n.º 7"),
        ("CompanyStatusChanged", {"status": "approved"}, "Empresa aprovada", "já pode receber"),
        ("CompanyStatusChanged", {"status": "rejected", "reason": "NIF inválido"}, "Empresa não aprovada", "NIF inválido"),
        ("DocumentExpiring", {"document": "Alvará", "days_left": 1}, "Documento a vencer", "«Alvará» vence em 1 dia."),
        ("DocumentExpiring", {"document": "Alvará", "days_left": 15}, "Documento a vencer", "15 dias."),
    ],
)
def test_each_event_notifies(client, db, sign_in, event, fields, title, in_body) -> None:
    user, headers = sign_in(UserRole.CLIENT)
    publish(event, {"db": db, "recipients": [user.id], **fields})
    db.commit()

    body = client.get(URL, headers=headers).json()
    assert body["unread_count"] == 1
    [item] = body["items"]
    assert (item["event"], item["title"]) == (event, title)
    assert in_body in item["body"]
    assert item["request_id"] == fields.get("request_id")
    assert item["read_at"] is None


@pytest.mark.parametrize("state", ["draft", "confirmed", "awaiting_approval"])
def test_states_with_their_own_event_do_not_notify_twice(client, db, sign_in, state) -> None:
    user, _ = sign_in(UserRole.CLIENT)
    publish("StateChanged", {"db": db, "recipients": [user.id], "request_id": 1, "state": state})
    db.commit()
    assert titles(db) == []


def test_every_recipient_gets_one_and_sees_only_the_own(client, db, sign_in) -> None:
    (a, a_headers), (b, b_headers), (_, c_headers) = (sign_in(UserRole.CLIENT) for _ in range(3))
    publish("RequestCreated", {"db": db, "recipients": [a.id, b.id, a.id], "request_id": 1})
    db.commit()

    counts = [
        len(client.get(URL, headers=headers).json()["items"])
        for headers in (a_headers, b_headers, c_headers)
    ]
    assert counts == [1, 1, 0]

    of_a = client.get(URL, headers=a_headers).json()["items"][0]["id"]
    assert client.patch(f"{URL}/{of_a}/read", headers=b_headers).status_code == 404
    assert client.get(URL, headers=a_headers).json()["unread_count"] == 1


def test_cancelled_operation_leaves_no_notification(client, db, sign_in) -> None:
    user, _ = sign_in(UserRole.CLIENT)
    publish("RequestCreated", {"db": db, "recipients": [user.id], "request_id": 1})
    db.rollback()
    assert titles(db) == []


def test_event_with_a_missing_field_says_which(client, db) -> None:
    with pytest.raises(ValueError, match="StateChanged: falta o campo 'state'"):
        publish("StateChanged", {"db": db, "recipients": [1], "request_id": 1})


def test_mark_as_read_filter_and_pages(client, db, sign_in) -> None:
    user, headers = sign_in(UserRole.EMPLOYEE)
    for number in range(1, 6):
        publish("RequestCreated", {"db": db, "recipients": [user.id], "request_id": number})
        db.flush()
    db.commit()

    def page(**params) -> dict:
        return client.get(URL, headers=headers, params=params).json()

    first = page(limit=2)
    assert [item["request_id"] for item in first["items"]] == [5, 4]
    second = page(limit=2, before_id=first["items"][-1]["id"])
    assert [item["request_id"] for item in second["items"]] == [3, 2]

    newest = first["items"][0]["id"]
    read = client.patch(f"{URL}/{newest}/read", headers=headers)
    assert read.status_code == 200 and read.json()["read_at"]
    again = client.patch(f"{URL}/{newest}/read", headers=headers)
    assert again.json()["read_at"] == read.json()["read_at"]
    assert page()["unread_count"] == 4
    assert newest not in [item["id"] for item in page(unread=True)["items"]]


def test_needs_a_session(client) -> None:
    assert client.get(URL).status_code == 401
    assert client.patch(f"{URL}/1/read").status_code == 401
