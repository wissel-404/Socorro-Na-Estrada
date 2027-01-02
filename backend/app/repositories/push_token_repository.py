"""Responsável: Henrique (H04)."""

import uuid
from collections.abc import Collection, Sequence
from datetime import datetime

from sqlalchemy import delete, or_, select, update
from sqlalchemy.orm import Session

from app.models.push_token import PushToken
from app.models.session import UserSession
from app.models.user import User, UserStatus


def replace(db: Session, session_id: uuid.UUID, token: str) -> None:
    """Um telemóvel por sessão, e cada telemóvel só na última sessão que o usou."""
    db.execute(
        delete(PushToken).where(
            or_(PushToken.session_id == session_id, PushToken.token == token)
        )
    )
    db.add(PushToken(session_id=session_id, token=token))


def delete_of_session(db: Session, session_id: uuid.UUID) -> None:
    db.execute(delete(PushToken).where(PushToken.session_id == session_id))


def delete_ids(db: Session, ids: Collection[int]) -> None:
    db.execute(delete(PushToken).where(PushToken.id.in_(ids)))


def list_active(
    db: Session, user_ids: Collection[int], now: datetime
) -> Sequence[tuple[int, int, str]]:
    """(user_id, id, token) das sessões abertas de contas activas."""
    return [
        tuple(row)
        for row in db.execute(
            select(UserSession.user_id, PushToken.id, PushToken.token)
            .join(UserSession, UserSession.id == PushToken.session_id)
            .join(User, User.id == UserSession.user_id)
            .where(
                UserSession.user_id.in_(user_ids),
                UserSession.revoked_at.is_(None),
                UserSession.expires_at > now,
                User.status == UserStatus.ACTIVE,
            )
            .order_by(PushToken.id)
        )
    ]


def save_ticket(db: Session, token_id: int, ticket_id: str, now: datetime) -> None:
    """Guarda o ticket só se não houver outro à espera de confirmação."""
    db.execute(
        update(PushToken)
        .where(PushToken.id == token_id, PushToken.ticket_id.is_(None))
        .values(ticket_id=ticket_id, ticket_at=now)
    )


def list_tickets(db: Session, before: datetime, limit: int) -> Sequence[PushToken]:
    return db.scalars(
        select(PushToken)
        .where(PushToken.ticket_id.is_not(None), PushToken.ticket_at <= before)
        .order_by(PushToken.ticket_at)
        .limit(limit)
    ).all()
