from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


def normalize_phone(value: str) -> str:
    digits = "".join(character for character in value if character.isdigit())
    if not digits:
        raise ValueError("phone must contain digits")
    return digits


class CustomerCreate(BaseModel):
    tenant_id: UUID
    name: str = Field(min_length=1, max_length=150)
    phone: str = Field(min_length=8, max_length=32)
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
    created_at: datetime
    updated_at: datetime
