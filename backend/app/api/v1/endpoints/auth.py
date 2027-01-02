"""Autenticação. Responsável: Henrique (H02)."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import (
    AccountResponse,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
)
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Autenticação"])

Database = Annotated[Session, Depends(get_db)]
Bearer = Annotated[
    HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))
]


@router.post(
    "/register", response_model=AccountResponse, status_code=status.HTTP_201_CREATED
)
def register(data: RegisterRequest, db: Database) -> User:
    """Criar a conta de um cliente, de uma empresa ou de um funcionário."""
    return auth_service.register(db, data)


@router.post("/login")
def login(data: LoginRequest, db: Database) -> TokenResponse:
    """Iniciar sessão com e-mail ou telefone."""
    return auth_service.login(db, data)


@router.post("/refresh")
def refresh(data: RefreshRequest, db: Database) -> TokenResponse:
    """Renovar a sessão. O refresh_token anterior deixa de servir."""
    return auth_service.refresh(db, data.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(credentials: Bearer, db: Database) -> None:
    """Terminar a sessão deste dispositivo."""
    if credentials is None:
        raise AppError(401)
    auth_service.logout(db, credentials.credentials)
