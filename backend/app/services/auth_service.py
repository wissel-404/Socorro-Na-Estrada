"""Registo, início de sessão e sessões. Responsável: Henrique (H02).

O access token dura pouco e aponta para uma sessão na base de dados. A sessão é
verificada em cada pedido, por isso sair ou revogar tem efeito imediato.
O refresh token muda sempre que é usado. Se aparecer um antigo, é sinal de que
foi copiado e a sessão é terminada (evento de segurança da RN02).
"""

import hashlib
import hmac
import secrets
import uuid
from datetime import UTC, datetime, timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import AppError
from app.core.events import after_commit
from app.core.realtime import hub
from app.models.session import UserSession
from app.models.user import User, UserStatus
from app.repositories import user_repository
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    normalize_phone,
)

_ALGORITHM = "HS256"
# Com rede fraca, a app pode não receber o token novo e tentar outra vez com o
# antigo. Dentro deste tempo conta como repetição, não como token copiado.
_RETRY_WINDOW = timedelta(seconds=30)

_hasher = PasswordHasher()
# Usado quando a conta não existe, para os dois casos demorarem o mesmo.
_DUMMY_HASH = _hasher.hash(secrets.token_urlsafe())


def _now() -> datetime:
    return datetime.now(UTC)


def _utc(value: datetime) -> datetime:
    """O SQLite devolve as datas sem fuso; nós guardamos sempre em UTC."""
    return value if value.tzinfo else value.replace(tzinfo=UTC)


def _digest(secret: str) -> str:
    return hashlib.sha256(secret.encode()).hexdigest()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def register(db: Session, data: RegisterRequest) -> User:
    user = User(
        name=data.name,
        email=data.email,
        phone=data.phone,
        password_hash=hash_password(data.password),
        role=data.role,
        status=UserStatus.ACTIVE,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AppError(
            409, "Já existe uma conta com este e-mail ou telefone.", "account_exists"
        ) from None
    return user


def login(db: Session, data: LoginRequest) -> TokenResponse:
    identifier = data.identifier.strip()
    try:
        phone = normalize_phone(identifier)
    except ValueError:
        phone = identifier
    user = user_repository.get_by_email_or_phone(db, identifier.lower(), phone)

    valid = verify_password(user.password_hash if user else _DUMMY_HASH, data.password)
    if user is None or not valid:
        raise AppError(401, "Credenciais inválidas.", "invalid_credentials")
    _require_active(user)

    session = UserSession(id=uuid.uuid4(), user_id=user.id)
    tokens = _issue_tokens(session)
    db.add(session)
    db.commit()
    return tokens


def refresh(db: Session, refresh_token: str) -> TokenResponse:
    session_id, _, secret = refresh_token.partition(".")
    try:
        session = user_repository.lock_session(db, uuid.UUID(session_id))
    except ValueError:
        session = None
    if session is None or not _is_open(session):
        raise AppError(401)

    digest = _digest(secret)
    is_current = hmac.compare_digest(digest, session.refresh_hash)
    is_retry = (
        session.previous_hash is not None
        and session.rotated_at is not None
        and hmac.compare_digest(digest, session.previous_hash)
        and _now() - _utc(session.rotated_at) <= _RETRY_WINDOW
    )
    if not (is_current or is_retry):
        _end_session(db, session)
        raise AppError(401)
    _require_active(db.get_one(User, session.user_id))

    if is_current:
        session.previous_hash = session.refresh_hash
        session.rotated_at = _now()
    tokens = _issue_tokens(session)
    db.commit()
    return tokens


def authenticate(db: Session, access_token: str) -> tuple[User, UserSession]:
    """Devolve o utilizador e a sessão aberta do access token, ou 401."""
    try:
        claims = jwt.decode(
            access_token,
            settings.secret_key,
            algorithms=[_ALGORITHM],
            options={"require": ["exp", "sid"]},
        )
        session = db.get(UserSession, uuid.UUID(claims["sid"]), populate_existing=True)
    except (jwt.InvalidTokenError, ValueError):
        raise AppError(401) from None
    if session is None or not _is_open(session):
        raise AppError(401)
    user = db.get_one(User, session.user_id)
    _require_active(user)
    return user, session


def logout(db: Session, access_token: str) -> None:
    _, session = authenticate(db, access_token)
    _end_session(db, session)


def _end_session(db: Session, session: UserSession) -> None:
    user_id, session_id = session.user_id, session.id
    session.revoked_at = _now()
    db.commit()
    hub.close_session(user_id, session_id)


def revoke_user_sessions(
    db: Session, user_id: int, keep: uuid.UUID | None = None
) -> None:
    """Termina as sessões do utilizador por segurança. O commit é de quem chama."""
    user_repository.revoke_sessions(db, user_id, _now(), keep)
    after_commit(db, lambda: hub.close_user(user_id, keep))


def seconds_left(session: UserSession) -> float:
    return (_utc(session.expires_at) - _now()).total_seconds()


def _is_open(session: UserSession) -> bool:
    return session.revoked_at is None and _utc(session.expires_at) > _now()


def _require_active(user: User) -> None:
    if user.status != UserStatus.ACTIVE:
        raise AppError(403, "Esta conta está suspensa.", "account_suspended")


def _issue_tokens(session: UserSession) -> TokenResponse:
    """Põe um refresh token novo na sessão e assina um access token."""
    secret = secrets.token_urlsafe(32)
    session.refresh_hash = _digest(secret)
    session.expires_at = _now() + timedelta(days=settings.session_days)
    lifetime = timedelta(minutes=settings.access_token_minutes)
    access_token = jwt.encode(
        {"sid": str(session.id), "exp": _now() + lifetime},
        settings.secret_key,
        algorithm=_ALGORITHM,
    )
    return TokenResponse(
        access_token=access_token,
        refresh_token=f"{session.id.hex}.{secret}",
        expires_in=int(lifetime.total_seconds()),
    )
