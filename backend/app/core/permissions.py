"""Utilizador autenticado e permissões por perfil. Responsável: Henrique (H03).

Os outros domínios importam isto a partir de app.contracts.platform.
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
    """Devolve o utilizador autenticado, ou 401."""
    user, _ = auth_service.authenticate(db, access_token)
    return user


def require_role(*roles: UserRole) -> Callable[..., User]:
    """Cria a dependência que devolve o utilizador, ou 403 se não tiver um dos `roles`.

    Um perfil desligado em ENABLED_AREAS é sempre recusado.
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
