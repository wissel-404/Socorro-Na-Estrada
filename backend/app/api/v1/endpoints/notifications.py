"""Notificações. Responsável: Henrique (H04)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.permissions import get_current_session, require_role
from app.db.session import get_db
from app.models.notification import Notification
from app.models.session import UserSession
from app.models.user import User, UserRole
from app.schemas.notification import (
    NotificationList,
    NotificationResponse,
    PushTokenRequest,
)
from app.services import notification_service, push_service

router = APIRouter(prefix="/notifications", tags=["Notificações"])

AnyUser = Annotated[User, Depends(require_role(*UserRole))]
CurrentSession = Annotated[UserSession, Depends(get_current_session)]
Database = Annotated[Session, Depends(get_db)]


@router.get("")
def list_notifications(
    user: AnyUser,
    db: Database,
    unread: Annotated[bool, Query(description="Só as que estão por ler")] = False,
    before_id: Annotated[
        int | None, Query(description="Último id da página anterior")
    ] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> NotificationList:
    """Listar as próprias notificações, da mais recente para a mais antiga."""
    return notification_service.list_notifications(
        db, user.id, unread=unread, before_id=before_id, limit=limit
    )


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
def mark_as_read(notification_id: int, user: AnyUser, db: Database) -> Notification:
    """Marcar uma notificação como lida."""
    return notification_service.mark_as_read(db, user.id, notification_id)


@router.post("/push-token", status_code=204)
def register_push_token(
    data: PushTokenRequest, _: AnyUser, session: CurrentSession, db: Database
) -> None:
    """Registar este telemóvel para receber avisos. Substitui o registo anterior."""
    push_service.register_token(db, session.id, data.token)


@router.delete("/push-token", status_code=204)
def remove_push_token(_: AnyUser, session: CurrentSession, db: Database) -> None:
    """Deixar de receber avisos neste telemóvel."""
    push_service.remove_token(db, session.id)
