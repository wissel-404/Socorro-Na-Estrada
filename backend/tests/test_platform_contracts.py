from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.contracts.platform import get_current_user, publish, subscribe
from app.core.errors import register_error_handling
from app.db.session import get_db
from app.models.user import User, UserRole


def test_event_bus_delivers_payload() -> None:
    received: list[object] = []
    subscribe("Test", received.append)

    publish("Test", {"id": 1})

    assert received == [{"id": 1}]


def test_get_current_user_by_header(db) -> None:
    user = User(name="Ana", email="a@x.ao", phone="900", password_hash="x", role=UserRole.CLIENT)
    db.add(user)
    db.commit()

    probe = FastAPI()
    register_error_handling(probe)
    probe.dependency_overrides[get_db] = lambda: db

    @probe.get("/me")
    def me(current: User = Depends(get_current_user)) -> dict[str, int]:
        return {"id": current.id}

    http = TestClient(probe)
    assert http.get("/me", headers={"X-User-Id": str(user.id)}).json() == {"id": user.id}
    assert http.get("/me").status_code == 401
