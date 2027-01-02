"""Barramento de eventos interno e síncrono (H01).

Os handlers correm dentro da chamada de quem publica. Para partilhar a mesma
transacção, quem publica manda a sessão no payload, ex.: {"db": db,
"request_id": 1}, e os handlers usam-na sem fazer commit. Se um handler
falhar, a operação inteira é cancelada.
"""

from collections import defaultdict
from collections.abc import Callable
from typing import Any

Handler = Callable[[Any], None]

_handlers: dict[str, list[Handler]] = defaultdict(list)


def subscribe(event: str, handler: Handler) -> None:
    """Regista o `handler` para o `event`. Chamar na importação do módulo."""
    if handler not in _handlers[event]:
        _handlers[event].append(handler)


def publish(event: str, payload: Any = None) -> None:
    """Chama todos os handlers do `event`, pela ordem em que foram registados."""
    for handler in list(_handlers[event]):
        handler(payload)
