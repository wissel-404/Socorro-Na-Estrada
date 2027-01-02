"""Utilizador autenticado e permissões por perfil. Responsável: Henrique (H03).

The other domains import these from app.contracts.platform.
"""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import AppError
from app.db.session import get_db
from app.models.user import User, UserRole
from app.services import auth_service

_bearer = HTTPBearer(auto_error=False, description="access_token do início de sessão")


def get_access_token(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> str:
    if credentials is None:
        raise AppError(401)
    return credentials.credentials


def get_current_user(
    access_token: Annotated[str, Depends(get_access_token)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """Return the authenticated user, or 401."""
    user, _ = auth_service.authenticate(db, access_token)
    return user


def require_role(*roles: UserRole) -> Callable[..., User]:
    """Dependency factory: returns the user, or 403 without one of `roles`.

    A profile turned off in ENABLED_AREAS is always refused.
    """
    if not roles:
        raise ValueError("require_role precisa de pelo menos um perfil.")

    def dependency(user: Annotated[User, Depends(get_current_user)]) -> User:
        if user.role not in roles:
            raise AppError(403)
        if user.role.value not in settings.enabled_areas:
            raise AppError(403, "Este perfil não está activo.")
        return user

    return dependency
