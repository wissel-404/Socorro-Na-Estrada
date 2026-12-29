"""Platform contracts (owner: Henrique).

PROVISIONAL versions, see docs/architecture.md:
- get_current_user: picks the user from the X-User-Id header (no token yet).
  The real one arrives with H03.
- require_role: lets everyone through. The real one arrives with H03.
- audit: writes to the log only. The real one arrives with H05.
- save_file, publish, subscribe: already real.
A disabled profile (ENABLED_AREAS) is already refused by require_role.
The signatures stay the same when the real versions replace these.
"""

import logging
from collections.abc import Callable

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import AppError
from app.core.events import publish, subscribe
from app.core.storage import save_file
from app.db.session import get_db
from app.models.user import User, UserRole

logger = logging.getLogger("hawraf.audit")

__all__ = [
    "audit",
    "get_current_user",
    "publish",
    "require_role",
    "save_file",
    "subscribe",
]


def get_current_user(
    x_user_id: int | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    """Return the authenticated user (provisional: chosen by header)."""
    user = db.get(User, x_user_id) if x_user_id is not None else None
    if user is None:
        raise AppError(401)
    return user


def require_role(*roles: UserRole) -> Callable[..., User]:
    """Dependency factory that blocks users without one of `roles`."""

    def dependency(user: User = Depends(get_current_user)) -> User:
        if user.role.value not in settings.enabled_areas:
            raise AppError(403, "Este perfil não está activo.")
        return user  # provisional: `roles` is checked from H03 on

    return dependency


def audit(actor: int | None, action: str, entity: str, entity_id: int | None) -> None:
    """Record a relevant operation (provisional: log only)."""
    logger.info(
        "audit actor=%s action=%s entity=%s id=%s", actor, action, entity, entity_id
    )
