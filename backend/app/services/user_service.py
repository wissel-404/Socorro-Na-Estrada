"""Perfil do utilizador. Responsável: Henrique (H03)."""

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import ProfileUpdate


def update_profile(db: Session, user: User, data: ProfileUpdate) -> User:
    user.name = data.name
    db.commit()
    return user
