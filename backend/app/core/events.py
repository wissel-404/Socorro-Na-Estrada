"""Internal synchronous event bus (H01).

Handlers run in the publisher's call, so they share its database
transaction. A failing handler propagates the error and aborts the operation.
"""

from collections import defaultdict
from collections.abc import Callable
from typing import Any

Handler = Callable[[Any], None]

_handlers: dict[str, list[Handler]] = defaultdict(list)


def subscribe(event: str, handler: Handler) -> None:
    """Register `handler` for `event`."""
    if handler not in _handlers[event]:
        _handlers[event].append(handler)


def publish(event: str, payload: Any = None) -> None:
    """Call every handler subscribed to `event`, in subscription order."""
    for handler in list(_handlers[event]):
        handler(payload)


def clear_handlers() -> None:
    """Remove all handlers. For tests only."""
    _handlers.clear()
