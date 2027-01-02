"""Contratos da Plataforma. Responsável: Henrique. Ver docs/architecture.md.

Ainda provisório: até à H05, a auditoria só escreve no log.

Exemplo de uso num endpoint:
    user: Annotated[User, Depends(require_role(UserRole.CLIENT))]
"""

import logging

from app.core.events import publish, subscribe
from app.core.permissions import get_current_user, require_role
from app.core.storage import save_file

logger = logging.getLogger("hawraf.audit")

__all__ = [
    "audit",
    "get_current_user",
    "publish",
    "require_role",
    "save_file",
    "subscribe",
]


def audit(actor: int | None, action: str, entity: str, entity_id: int | None) -> None:
    """Regista uma operação relevante (provisório: só no log)."""
    logger.info(
        "audit actor=%s action=%s entity=%s id=%s", actor, action, entity, entity_id
    )
