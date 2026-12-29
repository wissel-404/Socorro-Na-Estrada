"""Internal synchronous event bus (H01).

Handlers run in the publisher's call. To share its transaction, the publisher
puts its session in the payload, e.g. {"db": db, "request_id": 1}, and the
handlers use it without committing. A failing handler aborts the operation.
"""

from collections import defaultdict
from collections.abc import Callable
from typing import Any

Handler = Callable[[Any], None]

_handlers: dict[str, list[Handler]] = defaultdict(list)


def subscribe(event: str, handler: Handler) -> None:
    """Register `handler` for `event`. Call it when the module is imported."""
    if handler not in _handlers[event]:
        _handlers[event].append(handler)


def publish(event: str, payload: Any = None) -> None:
    """Call every handler subscribed to `event`, in subscription order."""
    for handler in list(_handlers[event]):
        handler(payload)
