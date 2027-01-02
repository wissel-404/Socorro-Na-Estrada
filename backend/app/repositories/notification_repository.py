"""Responsável: Henrique (H04)."""

from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.notification import Notification


def list_for_user(
    db: Session, user_id: int, *, unread: bool, before_id: int | None, limit: int
) -> Sequence[Notification]:
    """Mais recentes primeiro. `before_id` é o último id da página anterior."""
    query = select(Notification).where(Notification.user_id == user_id)
    if unread:
        query = query.where(Notification.read_at.is_(None))
    if before_id is not None:
        query = query.where(Notification.id < before_id)
    return db.scalars(query.order_by(Notification.id.desc()).limit(limit)).all()


def count_unread(db: Session, user_id: int) -> int:
    return db.scalar(
        select(func.count())
        .select_from(Notification)
        .where(Notification.user_id == user_id, Notification.read_at.is_(None))
    )


def get_for_user(db: Session, user_id: int, notification_id: int) -> Notification | None:
    return db.scalar(
        select(Notification).where(
            Notification.id == notification_id, Notification.user_id == user_id
        )
    )
