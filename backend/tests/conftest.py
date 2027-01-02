"""Configuração comum dos testes (H01).

Os testes usam uma base própria, nunca o Neon. Por omissão é SQLite em memória;
para usar PostgreSQL, definir TEST_DATABASE_URL. As tabelas vêm do
Base.metadata.create_all, para ninguém ficar à espera das migrações.
"""

import os

os.environ["SCHEDULER_ENABLED"] = "false"  # antes de importar a app

from collections.abc import Callable, Generator
from functools import partial

import pytest
from argon2 import PasswordHasher
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401  (regista todos os modelos)
from app.core import events
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.user import User, UserRole
from app.schemas.auth import LoginRequest
from app.services import auth_service, push_service

# O Argon2 é lento de propósito. Como os testes criam muitas contas, usam o custo
# mínimo; a aplicação mantém o valor de origem da biblioteca.
auth_service._hasher = PasswordHasher(time_cost=1, memory_cost=8, parallelism=1)

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "sqlite+pysqlite:///:memory:")

_engine_args: dict = {}
if TEST_DATABASE_URL.startswith("sqlite"):
    _engine_args = {"connect_args": {"check_same_thread": False}, "poolclass": StaticPool}

engine = create_engine(TEST_DATABASE_URL, **_engine_args)
TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)


@pytest.fixture(autouse=True)
def _clean_database() -> Generator[None, None, None]:
    handlers = {name: list(items) for name, items in events._handlers.items()}
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)
    # Desfaz só o que o teste registou; os handlers da aplicação ficam.
    events._handlers.clear()
    events._handlers.update(handlers)


@pytest.fixture(autouse=True)
def push_jobs(monkeypatch: pytest.MonkeyPatch) -> list[Callable[[], None]]:
    """Guarda os envios de push em vez de os fazer: os testes nunca falam com a Expo."""
    jobs: list[Callable[[], None]] = []

    class Recorder:
        def submit(self, function: Callable, *args: object) -> None:
            jobs.append(partial(function, *args))

    monkeypatch.setattr(push_service, "_executor", Recorder())
    monkeypatch.setattr(push_service, "SessionLocal", TestingSession)
    return jobs


@pytest.fixture
def db() -> Generator[Session, None, None]:
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def sign_in(db: Session) -> Callable[[UserRole], tuple[User, dict[str, str]]]:
    """Cria uma conta com o perfil pedido e devolve-a com os headers HTTP.

    user, headers = sign_in(UserRole.CLIENT)
    client.get("/api/v1/vehicles", headers=headers)
    """
    password = "palavra-passe"
    password_hash = auth_service.hash_password(password)

    def create(role: UserRole) -> tuple[User, dict[str, str]]:
        number = db.query(User).count()
        user = User(
            name=f"Utilizador {number}",
            email=f"utilizador{number}@exemplo.ao",
            phone=f"+2449{number:08}",
            password_hash=password_hash,
            role=role,
        )
        db.add(user)
        db.commit()
        tokens = auth_service.login(
            db, LoginRequest(identifier=user.email, password=password)
        )
        return user, {"Authorization": f"Bearer {tokens.access_token}"}

    return create


@pytest.fixture
def client(db: Session) -> Generator[TestClient, None, None]:
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
