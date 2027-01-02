"""Responsável: Henrique (H04)."""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event: str
    title: str
    body: str
    request_id: int | None
    read_at: datetime | None
    created_at: datetime


class NotificationList(BaseModel):
    items: list[NotificationResponse]
    unread_count: int = Field(description="Total por ler, e não só nesta página")


class PushTokenRequest(BaseModel):
    token: Annotated[
        str,
        Field(
            max_length=255,
            pattern=r"^Expo(nent)?PushToken\[[^\[\]\s]+\]$",
            description="Valor de getExpoPushTokenAsync na aplicação",
        ),
    ]
