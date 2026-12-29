"""Logs with date, level and origin, without sensitive data (RNF23)."""

import logging
import re

from app.core.config import settings

_SENSITIVE = re.compile(
    r"""(?ix)
    (["']?\b(?:password|password_hash|senha|palavra[-_]passe|secret(?:_key)?
        |(?:access_|refresh_)?token|authorization)\b["']?\s*[:=]\s*)
    (?:"[^"]*"|'[^']*'|(?:bearer\s+)?[^\s,;&}]+)
    """
)


class RedactingFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return _SENSITIVE.sub(r"\1***", super().format(record))


def configure_logging() -> None:
    """Attach one handler to the "hawraf" logger. Safe to call twice."""
    logger = logging.getLogger("hawraf")
    logger.setLevel(settings.log_level.upper())
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            RedactingFormatter("%(asctime)s %(levelname)s %(name)s %(message)s")
        )
        logger.addHandler(handler)
