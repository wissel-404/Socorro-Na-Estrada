"""Responsável: Henrique (H03)."""

from pydantic import BaseModel, ConfigDict

from app.schemas.auth import Name


class ProfileUpdate(BaseModel):
    """Only the name. Contacts need verification first (RN60, H07)."""

    model_config = ConfigDict(extra="forbid")

    name: Name
