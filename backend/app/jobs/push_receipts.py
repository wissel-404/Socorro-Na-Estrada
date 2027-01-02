"""Responsável: Henrique (H04)."""

from sqlalchemy.orm import Session

from app.core.scheduler import periodic
from app.services import push_service


@periodic(seconds=300, module="notifications")
def check_push_receipts(db: Session) -> None:
    push_service.check_receipts(db)
