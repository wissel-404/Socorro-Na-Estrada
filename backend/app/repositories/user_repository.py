"""Contas e sessões. Responsável: Henrique (H02)."""

import uuid
from datetime import datetime

from sqlalchemy import or_, select, update
from sqlalchemy.orm import Session

from app.models.session import UserSession
from app.models.user import User


def get_by_email_or_phone(db: Session, email: str, phone: str) -> User | None:
    return db.scalar(select(User).where(or_(User.email == email, User.phone == phone)))


def lock_session(db: Session, session_id: uuid.UUID) -> UserSession | None:
    """Read a session, blocking other refreshes of it until the commit."""
    return db.scalar(
        select(UserSession)
        .where(UserSession.id == session_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )


def revoke_sessions(
    db: Session, user_id: int, now: datetime, keep: uuid.UUID | None = None
) -> None:
    query = update(UserSession).where(
        UserSession.user_id == user_id, UserSession.revoked_at.is_(None)
    )
    if keep is not None:
        query = query.where(UserSession.id != keep)
    db.execute(query.values(revoked_at=now))
