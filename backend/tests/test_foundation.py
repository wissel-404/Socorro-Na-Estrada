"""H01: erros, logs, áreas, ficheiros e tarefas periódicas."""

import asyncio
import io
import logging

import pytest
from fastapi import APIRouter, Depends, FastAPI, UploadFile
from fastapi.testclient import TestClient
from pydantic import BaseModel, ValidationError
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.api.v1.endpoints import vehicles
from app.api.v1.router import ENDPOINT_FILES, build_api_router
from app.contracts.platform import get_current_user, require_role
from app.core import scheduler, storage
from app.core.areas import ALL_AREAS
from app.core.config import Settings, settings
from app.core.errors import AppError, register_error_handling
from app.core.logging import RedactingFormatter
from app.models.user import User, UserRole


class Login(BaseModel):
    password: int


@pytest.fixture
def http() -> TestClient:
    probe = FastAPI()
    register_error_handling(probe)

    @probe.get("/conflict")
    def conflict() -> None:
        raise AppError(409, "Já existe.")

    @probe.get("/crash")
    def crash() -> None:
        phone = "923" + "000000"  # o log mostra linhas do código, não os valores
        raise RuntimeError(phone)

    @probe.post("/login")
    def login(_: Login) -> None: ...

    return TestClient(probe)


def test_errors_share_one_format(http: TestClient) -> None:
    assert http.get("/conflict").json() == {
        "error": {"code": "conflict", "message": "Já existe.", "details": []}
    }
    missing = http.get("/nothing")
    assert missing.status_code == 404
    assert missing.json()["error"]["message"] == "Recurso não encontrado."


def test_validation_error_does_not_return_the_input(http: TestClient) -> None:
    response = http.post("/login", json={"password": "segredo123"})
    assert response.status_code == 422
    assert "segredo123" not in response.text
    assert response.json()["error"]["details"][0]["field"] == "body.password"


def test_unexpected_error_is_logged_without_its_message(
    http: TestClient, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "app_env", "production")
    response = http.get("/crash")
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    assert response.headers["x-request-id"] in caplog.text
    assert "RuntimeError" in caplog.text
    assert "923000000" not in caplog.text


@pytest.mark.parametrize(
    "message",
    [
        "password=abc123",
        '{"password": "abc123"}',
        "Authorization: Bearer abc123",
        "refresh_token=abc123&x=1",
    ],
)
def test_logs_hide_secrets(message: str) -> None:
    record = logging.LogRecord("x", logging.INFO, "", 0, message, None, None)
    assert "abc123" not in RedactingFormatter("%(message)s").format(record)


def test_every_endpoint_file_is_registered_once() -> None:
    files = [file for group in ENDPOINT_FILES.values() for file in group]
    assert len(files) == len(set(files))
    assert set(ENDPOINT_FILES) <= set(ALL_AREAS)


def test_disabled_module_returns_404(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = APIRouter()
    fake.add_api_route("/vehicles", lambda: [])
    monkeypatch.setattr(vehicles, "router", fake)

    def status(areas: list[str]) -> int:
        probe = FastAPI()
        probe.include_router(build_api_router(areas))
        return TestClient(probe).get("/vehicles").status_code

    assert status(["vehicles"]) == 200
    assert status([]) == 404


def test_disabled_profile_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    probe = FastAPI()
    register_error_handling(probe)
    probe.dependency_overrides[get_current_user] = lambda: User(role=UserRole.CLIENT)

    @probe.get("/x", dependencies=[Depends(require_role(UserRole.CLIENT))])
    def endpoint() -> None: ...

    http = TestClient(probe)
    assert http.get("/x").status_code == 200
    monkeypatch.setattr(settings, "enabled_areas", ["admin"])
    assert http.get("/x").status_code == 403


def test_unknown_area_stops_the_start() -> None:
    with pytest.raises(ValidationError):
        Settings(enabled_areas=["veiculos"])


def test_save_file(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "upload_dir", str(tmp_path))
    reference = storage.save_file(UploadFile(io.BytesIO(b"%PDF-1.7"), filename="../a.exe"))
    assert reference.endswith(".pdf")
    assert (tmp_path / reference).read_bytes() == b"%PDF-1.7"

    with pytest.raises(AppError) as wrong_type:
        storage.save_file(UploadFile(io.BytesIO(b"MZ"), filename="a.pdf"))
    assert wrong_type.value.status_code == 415

    monkeypatch.setattr(settings, "max_upload_mb", 0)
    with pytest.raises(AppError) as too_large:
        storage.save_file(UploadFile(io.BytesIO(b"%PDF-1.7"), filename="a.pdf"))
    assert too_large.value.status_code == 413


def test_jobs_run_only_for_enabled_modules(monkeypatch: pytest.MonkeyPatch) -> None:
    TestingSession = sessionmaker(create_engine("sqlite://"))
    ran: list[str] = []
    monkeypatch.setattr(scheduler, "_jobs", [])
    monkeypatch.setattr(scheduler, "SessionLocal", TestingSession)
    monkeypatch.setattr(settings, "scheduler_enabled", True)
    monkeypatch.setattr(settings, "enabled_areas", ["payments"])

    @scheduler.periodic(seconds=0.01, module="payments")
    def active(db) -> None:
        db.execute(text("SELECT 1"))
        ran.append("active")
        if len(ran) == 1:
            raise RuntimeError  # a execução seguinte tem de acontecer na mesma

    @scheduler.periodic(seconds=0.01, module="documents")
    def inactive(db) -> None:
        ran.append("inactive")

    async def scenario() -> None:
        async with scheduler.running_jobs():
            for _ in range(200):
                if len(ran) >= 2:
                    break
                await asyncio.sleep(0.01)

    asyncio.run(scenario())
    assert len(ran) >= 2
    assert set(ran) == {"active"}
