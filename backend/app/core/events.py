"""Barramento de eventos interno e síncrono (H01).

Os handlers correm dentro da chamada de quem publica. Para partilhar a mesma
transacção, quem publica manda a sessão no payload, ex.: {"db": db,
"request_id": 1}, e os handlers usam-na sem fazer commit. Se um handler
falhar, a operação inteira é cancelada.

O que não se pode desfazer (WebSocket, push) passa por after_commit.
"""

import logging
from collections import defaultdict
from collections.abc import Callable
from typing import Any

from sqlalchemy import event as sa_event
from sqlalchemy.orm import Session, SessionTransaction

logger = logging.getLogger("hawraf.events")

Handler = Callable[[Any], None]

_handlers: dict[str, list[Handler]] = defaultdict(list)


def subscribe(event: str, handler: Handler) -> None:
    """Regista o `handler` para o `event`. Chamar na importação do módulo."""
    if handler not in _handlers[event]:
        _handlers[event].append(handler)


def publish(event: str, payload: Any = None) -> None:
    """Chama todos os handlers do `event`, pela ordem em que foram registados."""
    for handler in list(_handlers[event]):
        handler(payload)


_PENDING = "after_commit"
_MARKS = "after_commit_marks"


def after_commit(db: Session, callback: Callable[[], None]) -> None:
    """Chama `callback` quando a transacção ficar gravada; num rollback, esquece-o.

    O callback já não pode usar a sessão `db`.
    """
    db.info.setdefault(_PENDING, []).append(callback)


@sa_event.listens_for(Session, "after_transaction_create")
def _mark_savepoint(db: Session, transaction: SessionTransaction) -> None:
    if transaction.nested:
        marks = db.info.setdefault(_MARKS, [])
        marks.append(len(db.info.get(_PENDING, ())))


@sa_event.listens_for(Session, "after_rollback")
def _drop_savepoint(db: Session) -> None:
    """Um savepoint desfeito só leva consigo o que foi pedido dentro dele."""
    if db.in_nested_transaction() and db.info.get(_MARKS):
        del db.info.get(_PENDING, [])[db.info[_MARKS][-1]:]


@sa_event.listens_for(Session, "after_commit")
def _run_pending(db: Session) -> None:
    if db.in_nested_transaction():
        return  # só fechou um savepoint; falta o commit a sério
    for callback in db.info.pop(_PENDING, []):
        try:
            callback()
        except Exception as exc:
            # Já está gravado: um aviso falhado não pode dar erro ao utilizador.
            logger.error("after_commit erro %s", type(exc).__name__)


@sa_event.listens_for(Session, "after_transaction_end")
def _clean(db: Session, transaction: SessionTransaction) -> None:
    if transaction.nested:
        db.info[_MARKS].pop()
    elif transaction.parent is None:
        db.info.pop(_PENDING, None)
