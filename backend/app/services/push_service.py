"""Avisos no telemóvel pela Expo Push API. Responsável: Henrique (H04).

O envio corre numa thread à parte, depois do commit: a Expo nunca atrasa nem faz
falhar o pedido. Se não der para enviar, fica no log e a notificação continua na
lista. Documentação: https://docs.expo.dev/push-notifications/sending-notifications/
"""

import logging
import random
import time
import uuid
from collections.abc import Collection
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from itertools import batched
from typing import Any

import httpx
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import AppError
from app.db.session import SessionLocal
from app.repositories import push_token_repository

logger = logging.getLogger("hawraf.push")

_URL = "https://exp.host/--/api/v2/push"
_MAX_MESSAGES = 100  # limite da Expo por pedido
_MAX_RECEIPTS = 1000
_ATTEMPTS = 3
_RECEIPT_DELAY = timedelta(minutes=15)
_RECEIPT_LIFETIME = timedelta(hours=24)  # depois disto a Expo apaga-os

_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="push")


@dataclass(frozen=True)
class Push:
    user_id: int
    title: str
    body: str
    data: dict[str, Any]


def register_token(db: Session, session_id: uuid.UUID, token: str) -> None:
    for _ in range(2):
        push_token_repository.replace(db, session_id, token)
        try:
            db.commit()
            return
        except IntegrityError:
            db.rollback()  # outro pedido registou-o ao mesmo tempo: tentar de novo
    raise AppError(409)


def remove_token(db: Session, session_id: uuid.UUID) -> None:
    push_token_repository.delete_of_session(db, session_id)
    db.commit()


def send_later(pushes: Collection[Push]) -> None:
    """Agenda o envio. Chamar só depois do commit."""
    _executor.submit(_deliver, list(pushes))


def _deliver(pushes: list[Push]) -> None:
    try:
        now = datetime.now(UTC)
        with SessionLocal() as db:
            rows = push_token_repository.list_active(
                db, {push.user_id for push in pushes}, now
            )
        # A ligação à base fica livre enquanto se espera pela Expo.
        outgoing = [
            (token_id, _message(push, token))
            for push in pushes
            for user_id, token_id, token in rows
            if user_id == push.user_id
        ]
        for batch in batched(outgoing, _MAX_MESSAGES):
            tickets = _post("send", [message for _, message in batch])
            if tickets is not None:
                _save_tickets([token_id for token_id, _ in batch], tickets, now)
    except Exception as exc:
        # A mensagem pode ter dados pessoais: registar só o tipo.
        logger.error("push não enviado: %s", type(exc).__name__)


def _message(push: Push, token: str) -> dict[str, Any]:
    return {
        "to": token,
        "title": push.title,
        "body": push.body,
        "data": push.data,
        "sound": "default",
        # O funcionário tem 120 s para aceitar: não pode ficar à espera.
        "priority": "high",
    }


def _save_tickets(token_ids: list[int], tickets: list[dict], now: datetime) -> None:
    with SessionLocal.begin() as db:
        gone = []
        for token_id, ticket in zip(token_ids, tickets, strict=True):
            if ticket.get("status") == "ok":
                push_token_repository.save_ticket(db, token_id, ticket["id"], now)
            elif _error(ticket) == "DeviceNotRegistered":
                gone.append(token_id)
            else:
                logger.warning("push recusado: %s", _error(ticket))
        if gone:
            push_token_repository.delete_ids(db, gone)


def check_receipts(db: Session) -> None:
    """Confirma os envios e apaga os telemóveis que já não estão registados.

    O commit é de quem chama.
    """
    now = datetime.now(UTC)
    rows = push_token_repository.list_tickets(db, now - _RECEIPT_DELAY, _MAX_RECEIPTS)
    if not rows:
        return
    receipts = _post("getReceipts", {"ids": [row.ticket_id for row in rows]})
    if receipts is None:
        return
    gone = []
    for row in rows:
        receipt = receipts.get(row.ticket_id)
        if receipt is None:
            sent_at = row.ticket_at if row.ticket_at.tzinfo else row.ticket_at.replace(tzinfo=UTC)
            if now - sent_at < _RECEIPT_LIFETIME:
                continue  # ainda pode aparecer
        elif receipt.get("status") != "ok":
            if _error(receipt) == "DeviceNotRegistered":
                gone.append(row.id)
                continue
            logger.warning("push não entregue: %s", _error(receipt))
        row.ticket_id = row.ticket_at = None
    if gone:
        push_token_repository.delete_ids(db, gone)


def _error(result: dict) -> str:
    return (result.get("details") or {}).get("error", "sem código")


def _post(path: str, body: Any) -> Any | None:
    """Devolve o campo `data` da resposta, ou None se falhar."""
    headers = {}
    if settings.expo_access_token:
        headers["Authorization"] = f"Bearer {settings.expo_access_token}"
    for attempt in range(_ATTEMPTS):
        if attempt:
            time.sleep(2 ** (attempt - 1) + random.random())
        try:
            response = httpx.post(f"{_URL}/{path}", json=body, headers=headers, timeout=10)
        except httpx.TransportError as exc:
            reason = type(exc).__name__
            continue
        if response.status_code == 200:
            return response.json().get("data")
        reason = f"HTTP {response.status_code}"
        if response.status_code != 429 and response.status_code < 500:
            break  # o pedido está mal feito: repetir não resolve
    logger.warning("expo %s falhou: %s", path, reason)
    return None
