from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.appointment import AppointmentStatus


class AppointmentCreate(BaseModel):
    tenant_id: UUID
    customer_id: UUID
    professional_id: UUID
    service_id: UUID
    start_at: datetime
    end_at: datetime
    status: AppointmentStatus = AppointmentStatus.scheduled
    notes: str | None = None

    @model_validator(mode="after")
    def validate_time_range(self) -> "AppointmentCreate":
        if self.end_at <= self.start_at:
            raise ValueError("end_at must be later than start_at")
        return self


class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    customer_id: UUID
    professional_id: UUID
    service_id: UUID
    start_at: datetime
    end_at: datetime
    status: AppointmentStatus
    notes: str | None
    created_at: datetime
    updated_at: datetime
