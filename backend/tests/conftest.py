"""Shared test setup (H01).

Tests use their own database, never Neon. By default an in-memory SQLite;
set TEST_DATABASE_URL to use PostgreSQL. Tables come from
Base.metadata.create_all, so nobody waits for Alembic migrations.
"""

import os

os.environ["SCHEDULER_ENABLED"] = "false"  # before app is imported

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401  (regista todos os modelos)
from app.core import events
from app.db.base import Base
from app.db.session import get_db
from app.main import app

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
def client(db: Session) -> Generator[TestClient, None, None]:
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
