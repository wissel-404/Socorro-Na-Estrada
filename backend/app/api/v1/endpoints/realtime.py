"""Tempo real. Responsável: Henrique (H04)."""

import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool

from app.core.errors import AppError
from app.core.permissions import require_active_profile
from app.core.realtime import PROFILE_REFUSED, SESSION_ENDED, Connection, hub
from app.db.session import SessionLocal
from app.services import auth_service

router = APIRouter(tags=["Tempo real"])

_AUTH_SECONDS = 10.0


async def _read_token(websocket: WebSocket) -> str:
    """Lê {"type": "auth", "token": "..."}. Qualquer outra coisa conta como token vazio."""
    message = await websocket.receive()
    if message["type"] == "websocket.disconnect":
        raise WebSocketDisconnect(message.get("code", 1000))
    try:
        data = json.loads(message.get("text") or "")
    except (ValueError, RecursionError):
        return ""
    if not isinstance(data, dict) or data.get("type") != "auth":
        return ""
    token = data.get("token")
    return token if isinstance(token, str) else ""


def _open(connection: Connection, token: str) -> float:
    """Autentica, liga ao canal do utilizador e devolve os segundos até a sessão expirar."""
    with SessionLocal() as db:
        user, session = auth_service.authenticate(db, token)
        require_active_profile(user)
        connection.user_id, connection.session_id = user.id, session.id
        hub.add(connection)
        # A sessão pode ter terminado entre a leitura e o hub.add. Confirmar outra vez.
        _, session = auth_service.authenticate(db, token)
        return auth_service.seconds_left(session)


async def _send_pending(websocket: WebSocket, connection: Connection) -> None:
    while True:
        await websocket.send_json(await connection.pending.get())


async def _wait_disconnect(websocket: WebSocket) -> None:
    """Depois do token, o que a app enviar é ignorado."""
    while (await websocket.receive())["type"] != "websocket.disconnect":
        pass


async def _serve(websocket: WebSocket, connection: Connection, seconds: float) -> int | None:
    """Envia até a ligação acabar. Devolve o código de fecho, ou None se a app saiu."""
    tasks = [
        asyncio.create_task(_send_pending(websocket, connection)),
        asyncio.create_task(_wait_disconnect(websocket)),
    ]
    try:
        done, _ = await asyncio.wait(
            [*tasks, connection.closed],
            timeout=seconds,
            return_when=asyncio.FIRST_COMPLETED,
        )
    finally:
        for task in tasks:
            task.cancel()
        # Não usar gather: se o servidor cancelar aqui, troca a excepção de
        # cancelamento por outra que o Starlette não reconhece.
        await asyncio.wait(tasks)
        for task in tasks:
            if not task.cancelled():
                task.exception()  # a app saiu a meio de um envio: já se sabe
    if connection.closed.done():
        return connection.closed.result()
    return None if done else SESSION_ENDED


@router.websocket("/ws")
async def realtime(websocket: WebSocket) -> None:
    await websocket.accept()
    connection = Connection()
    code: int | None
    try:
        token = await asyncio.wait_for(_read_token(websocket), _AUTH_SECONDS)
        seconds = await run_in_threadpool(_open, connection, token)
        await websocket.send_json({"type": "ready"})
        code = await _serve(websocket, connection, seconds)
    except TimeoutError:
        code = SESSION_ENDED
    except AppError as error:
        code = SESSION_ENDED if error.status_code == 401 else PROFILE_REFUSED
    except WebSocketDisconnect:
        code = None
    finally:
        hub.remove(connection)
    if code is not None:
        try:
            await websocket.close(code)
        except (RuntimeError, WebSocketDisconnect):
            pass  # a app saiu entretanto
