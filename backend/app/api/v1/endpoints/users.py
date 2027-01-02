"""Perfil. Responsável: Henrique (H03)."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import AccountResponse
from app.schemas.user import ProfileUpdate
from app.services import user_service

router = APIRouter(prefix="/users", tags=["Perfil"])

CurrentUser = Annotated[User, Depends(get_current_user)]


@router.get("/me", response_model=AccountResponse)
def read_profile(user: CurrentUser) -> User:
    """Consultar o próprio perfil."""
    return user


@router.patch("/me", response_model=AccountResponse)
def update_profile(
    data: ProfileUpdate, user: CurrentUser, db: Annotated[Session, Depends(get_db)]
) -> User:
    """Actualizar o nome. O telefone muda-se com verificação (H07)."""
    return user_service.update_profile(db, user, data)
