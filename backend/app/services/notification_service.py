"""Notificações. Responsável: Henrique (H04).

Cada evento dos outros domínios gera uma notificação por destinatário, na mesma
transacção de quem publica: se a operação falhar, ninguém é notificado.
Quem publica escolhe os destinatários em "recipients" (ids de utilizadores).
Os campos de cada evento estão em docs/architecture.md.
"""

from collections.abc import Callable
from datetime import UTC, datetime
from functools import partial
from typing import Any

from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.core.events import after_commit, subscribe
from app.core.realtime import hub
from app.models.notification import Notification
from app.repositories import notification_repository
from app.schemas.notification import NotificationList, NotificationResponse
from app.services import push_service
from app.services.push_service import Push

Payload = dict[str, Any]
Text = tuple[str, str]  # título, texto

# Estes estados já têm evento próprio; sem isto, notificávamos duas vezes.
_STATES_WITH_OWN_EVENT = {
    "draft",  # ainda não foi submetido
    "confirmed",  # RequestCreated
    "awaiting_approval",  # QuoteSubmitted
}

_STATES: dict[str, Text] = {
    "assigning": ("À procura de funcionário", "Estamos a atribuir um funcionário ao pedido n.º {id}."),
    "no_provider": ("Sem funcionário disponível", "Ninguém pôde aceitar o pedido n.º {id}. Pode escolher outra empresa."),
    "accepted": ("Pedido aceite", "Um funcionário aceitou o pedido n.º {id}."),
    "on_the_way": ("Funcionário a caminho", "O funcionário do pedido n.º {id} está a caminho."),
    "arrived": ("Funcionário no local", "O funcionário do pedido n.º {id} chegou ao local."),
    "diagnosing": ("Diagnóstico iniciado", "Começou o diagnóstico do pedido n.º {id}."),
    "in_progress": ("Serviço iniciado", "Começou o serviço do pedido n.º {id}."),
    "awaiting_confirmation": ("Confirme a conclusão", "O serviço do pedido n.º {id} foi dado como concluído e aguarda confirmação."),
    "interrupted": ("Serviço interrompido", "O serviço do pedido n.º {id} foi interrompido."),
    "completed": ("Serviço concluído", "O pedido n.º {id} está concluído e aguarda pagamento."),
    "paid": ("Pagamento confirmado", "O pagamento do pedido n.º {id} foi confirmado."),
    "cancelled": ("Pedido cancelado", "O pedido n.º {id} foi cancelado."),
}

_COMPANY_STATUS: dict[str, Text] = {
    "approved": ("Empresa aprovada", "A sua empresa foi aprovada e já pode receber pedidos."),
    "rejected": ("Empresa não aprovada", "O registo da sua empresa não foi aprovado."),
    "suspended": ("Empresa suspensa", "A sua empresa foi suspensa e não recebe pedidos novos."),
}


def _request_created(payload: Payload) -> Text:
    return "Pedido registado", f"O pedido n.º {payload['request_id']} foi registado."


def _assignment_offered(payload: Payload) -> Text:
    return (
        "Novo pedido para si",
        f"Foi-lhe atribuído o pedido n.º {payload['request_id']}. Aceite ou rejeite dentro do prazo.",
    )


def _state_changed(payload: Payload) -> Text | None:
    state, request_id = payload["state"], payload["request_id"]
    if state in _STATES_WITH_OWN_EVENT:
        return None
    title, body = _STATES.get(
        state, ("Pedido actualizado", "O estado do pedido n.º {id} mudou.")
    )
    return title, body.format(id=request_id)


def _quote_submitted(payload: Payload) -> Text:
    return (
        "Orçamento para aprovar",
        f"Recebeu um orçamento para o pedido n.º {payload['request_id']}.",
    )


def _quote_decided(payload: Payload) -> Text:
    decision = "aceite" if payload["accepted"] else "rejeitado"
    return (
        f"Orçamento {decision}",
        f"O orçamento do pedido n.º {payload['request_id']} foi {decision}.",
    )


def _company_status_changed(payload: Payload) -> Text:
    title, body = _COMPANY_STATUS.get(
        payload["status"], ("Estado da empresa", "O estado da sua empresa mudou.")
    )
    reason = payload.get("reason")
    return title, f"{body} Motivo: {reason}" if reason else body


def _document_expiring(payload: Payload) -> Text:
    days = payload["days_left"]
    return (
        "Documento a vencer",
        f"O documento «{payload['document']}» vence em {days} {'dia' if days == 1 else 'dias'}.",
    )


_TEXTS: dict[str, Callable[[Payload], Text | None]] = {
    "RequestCreated": _request_created,
    "AssignmentOffered": _assignment_offered,
    "StateChanged": _state_changed,
    "QuoteSubmitted": _quote_submitted,
    "QuoteDecided": _quote_decided,
    "CompanyStatusChanged": _company_status_changed,
    "DocumentExpiring": _document_expiring,
}


def _notify(event: str, payload: Payload) -> None:
    try:
        db: Session = payload["db"]
        recipients = set(payload["recipients"])
        text = _TEXTS[event](payload)
    except KeyError as missing:
        raise _missing_field(event, missing) from None
    if text is None:
        return
    title, body = text
    notifications = [
        Notification(
            user_id=user_id,
            event=event,
            title=title,
            body=body[:500],
            request_id=payload.get("request_id"),
        )
        for user_id in sorted(recipients)
    ]
    if not notifications:
        return
    db.add_all(notifications)
    db.flush()  # para já terem id e data
    messages = [
        (item.user_id, NotificationResponse.model_validate(item).model_dump(mode="json"))
        for item in notifications
    ]
    after_commit(db, lambda: _send(messages))


def _send(messages: list[tuple[int, dict[str, Any]]]) -> None:
    for user_id, item in messages:
        hub.send(user_id, {"type": "notification", "data": item})
    push_service.send_later(
        [
            Push(
                user_id,
                item["title"],
                item["body"],
                {key: item[key] for key in ("id", "event", "request_id")},
            )
            for user_id, item in messages
        ]
    )


# Mensagens só para o WebSocket, sem notificação guardada: tipo e campos enviados.
_LIVE: dict[str, tuple[str, tuple[str, ...]]] = {
    "StateChanged": ("state_changed", ("request_id", "state")),
    "LocationUpdated": ("location_updated", ("request_id", "latitude", "longitude")),
}


def _send_live(event: str, payload: Payload) -> None:
    message_type, fields = _LIVE[event]
    try:
        db: Session = payload["db"]
        recipients = set(payload["recipients"])
        message = {"type": message_type, "data": jsonable_encoder({name: payload[name] for name in fields})}
    except KeyError as missing:
        raise _missing_field(event, missing) from None

    def send() -> None:
        for user_id in recipients:
            hub.send(user_id, message)

    after_commit(db, send)


def _missing_field(event: str, field: KeyError) -> ValueError:
    return ValueError(f"Evento {event}: falta o campo {field}. Ver docs/architecture.md.")


for _event in _TEXTS:
    subscribe(_event, partial(_notify, _event))
for _event in _LIVE:
    subscribe(_event, partial(_send_live, _event))


def list_notifications(
    db: Session, user_id: int, *, unread: bool, before_id: int | None, limit: int
) -> NotificationList:
    items = notification_repository.list_for_user(
        db, user_id, unread=unread, before_id=before_id, limit=limit
    )
    return NotificationList(
        items=[NotificationResponse.model_validate(item) for item in items],
        unread_count=notification_repository.count_unread(db, user_id),
    )


def mark_as_read(db: Session, user_id: int, notification_id: int) -> Notification:
    notification = notification_repository.get_for_user(db, user_id, notification_id)
    if notification is None:
        raise AppError(404)
    if notification.read_at is None:
        notification.read_at = datetime.now(UTC)
        db.commit()
    return notification
