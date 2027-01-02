"""Shared test setup (H01).

Tests use their own database, never Neon. By default an in-memory SQLite;
set TEST_DATABASE_URL to use PostgreSQL. Tables come from
Base.metadata.create_all, so nobody waits for Alembic migrations.
"""

import os

os.environ["SCHEDULER_ENABLED"] = "false"  # before app is imported

from collections.abc import Callable, Generator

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
from app.services import auth_service

# Argon2 is slow on purpose. Tests create many accounts, so they use its lowest
# cost; the application keeps the library's default.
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
    # Undo only what the test subscribed; keep the application's handlers.
    events._handlers.clear()
    events._handlers.update(handlers)


@pytest.fixture
def db() -> Generator[Session, None, None]:
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def sign_in(db: Session) -> Callable[[UserRole], tuple[User, dict[str, str]]]:
    """Create an account with a profile and return it with its HTTP headers.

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
