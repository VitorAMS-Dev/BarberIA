from datetime import date, datetime
import re
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


def normalize_phone(value: str) -> str:
    value = value.strip()
    if not re.fullmatch(r"\+[0-9 ().-]+", value):
        raise ValueError("phone must include a country calling code in E.164 format")
    digits = "".join(character for character in value if character.isdigit())
    if not re.fullmatch(r"[1-9][0-9]{1,14}", digits):
        raise ValueError("phone must be a valid E.164 number")
    return f"+{digits}"


class CustomerCreate(BaseModel):
    tenant_id: UUID
    name: str = Field(min_length=1, max_length=150)
    phone: str = Field(min_length=3, max_length=32)
    email: EmailStr | None = None
    birth_date: date | None = None
    notes: str | None = None

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        return normalize_phone(value)


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    name: str
    phone: str
    email: str | None
    birth_date: date | None
    notes: str | None
    is_active: bool
    anonymized_at: datetime | None
    created_at: datetime
    updated_at: datetime
