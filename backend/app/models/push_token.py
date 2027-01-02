"""Responsável: Henrique (H04)."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class PushToken(Base):
    """Telemóvel que recebe avisos. Pertence à sessão: sem sessão aberta, não recebe."""

    __tablename__ = "push_tokens"

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sessions.id"), unique=True)
    token: Mapped[str] = mapped_column(String(255), unique=True)
    # Um envio por confirmar na Expo. Um de cada vez chega para saber se o
    # telemóvel ainda está registado.
    ticket_id: Mapped[str | None] = mapped_column(String(64))
    ticket_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
