"""Responsável: Henrique (H02)."""

import re
from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)

from app.models.user import UserRole


def normalize_phone(value: str) -> str:
    """Devolve o telefone como +<país><número>. Sem indicativo, assume Angola."""
    digits = re.sub(r"[\s().-]", "", value)
    if digits.startswith("00"):
        digits = "+" + digits[2:]
    if re.fullmatch(r"9\d{8}", digits):
        digits = "+244" + digits
    if digits.startswith("+244"):
        valid = re.fullmatch(r"\+2449\d{8}", digits)
    else:
        valid = re.fullmatch(r"\+[1-9]\d{7,14}", digits)
    if not valid:
        raise ValueError("Número de telefone inválido.")
    return digits


Email = Annotated[EmailStr, AfterValidator(str.lower)]
Phone = Annotated[str, AfterValidator(normalize_phone)]
Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)
]


class RegisterRequest(BaseModel):
    name: Name
    email: Email
    phone: Phone
    password: str = Field(min_length=8, max_length=128)
    # Um administrador nunca se regista pela API pública.
    role: Literal[UserRole.CLIENT, UserRole.COMPANY, UserRole.EMPLOYEE]


class LoginRequest(BaseModel):
    identifier: str = Field(max_length=255, description="E-mail ou telefone")
    password: str = Field(max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(max_length=255)


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    phone: str
    role: UserRole


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = Field(description="Validade do access_token, em segundos")
