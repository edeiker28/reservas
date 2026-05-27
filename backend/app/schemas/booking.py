import uuid
from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, EmailStr, field_validator


class BookingCreate(BaseModel):
    service_id: uuid.UUID
    staff_id: uuid.UUID
    starts_at: datetime
    client_name: str
    client_email: EmailStr
    client_phone: str | None = None
    notes: str | None = None

    @field_validator("starts_at")
    @classmethod
    def must_be_timezone_aware(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            raise ValueError("starts_at must be timezone-aware (include UTC offset)")
        return v


class BookingOut(BaseModel):
    id: uuid.UUID
    service_id: uuid.UUID
    staff_id: uuid.UUID
    client_name: str
    client_email: str
    client_phone: str | None
    starts_at: datetime
    ends_at: datetime
    status: str
    notes: str | None

    model_config = {"from_attributes": True}


class BookingStatusUpdate(BaseModel):
    status: Literal["confirmed", "cancelled", "no_show", "completed"]
    notes: str | None = None
