"""Ligações WebSocket abertas, num canal por utilizador. Responsável: Henrique (H04).

Os services correm em threads e os WebSockets no event loop, por isso tudo o que
aqui se envia passa por call_soon_threadsafe. As ligações ficam em memória: a API
tem de correr com um só processo.
"""

import asyncio
import threading
import uuid
from collections import defaultdict
from collections.abc import Callable
from typing import Any

# Códigos de fecho que a app recebe. Ver docs/architecture.md.
SESSION_ENDED = 4401
PROFILE_REFUSED = 4403
TOO_SLOW = 1013

# Um cliente que não lê não pode encher a memória do servidor.
_MAX_PENDING = 100


class Connection:
    """Um dispositivo ligado. Criar dentro do event loop."""

    def __init__(self) -> None:
        self._loop = asyncio.get_running_loop()
        self.user_id = 0
        self.session_id: uuid.UUID | None = None
        self.pending: asyncio.Queue[dict[str, Any]] = asyncio.Queue()
        self.closed: asyncio.Future[int] = self._loop.create_future()

    def send(self, message: dict[str, Any]) -> None:
        self._call(self._send, message)

    def close(self, code: int) -> None:
        self._call(self._close, code)

    def _call(self, function: Callable[[Any], None], value: Any) -> None:
        try:
            self._loop.call_soon_threadsafe(function, value)
        except RuntimeError:
            pass  # o servidor está a desligar

    def _send(self, message: dict[str, Any]) -> None:
        if self.pending.qsize() >= _MAX_PENDING:
            self._close(TOO_SLOW)
        else:
            self.pending.put_nowait(message)

    def _close(self, code: int) -> None:
        if not self.closed.done():
            self.closed.set_result(code)


class Hub:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._connections: dict[int, set[Connection]] = defaultdict(set)

    def add(self, connection: Connection) -> None:
        with self._lock:
            self._connections[connection.user_id].add(connection)

    def remove(self, connection: Connection) -> None:
        with self._lock:
            connections = self._connections.get(connection.user_id)
            if connections is not None:
                connections.discard(connection)
                if not connections:
                    del self._connections[connection.user_id]

    def of_user(self, user_id: int) -> list[Connection]:
        with self._lock:
            return list(self._connections.get(user_id, ()))

    def send(self, user_id: int, message: dict[str, Any]) -> None:
        for connection in self.of_user(user_id):
            connection.send(message)

    def close_user(self, user_id: int, keep: uuid.UUID | None = None) -> None:
        """Desliga os dispositivos do utilizador, menos o da sessão `keep`."""
        for connection in self.of_user(user_id):
            if keep is None or connection.session_id != keep:
                connection.close(SESSION_ENDED)

    def close_session(self, user_id: int, session_id: uuid.UUID) -> None:
        for connection in self.of_user(user_id):
            if connection.session_id == session_id:
                connection.close(SESSION_ENDED)


hub = Hub()
