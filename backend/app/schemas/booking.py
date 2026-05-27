import uuid
from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, EmailStr, Field, field_validator


class BookingCreate(BaseModel):
    service_id: uuid.UUID
    staff_id: uuid.UUID
    starts_at: datetime
    client_name: str = Field(..., min_length=1, max_length=200)
    client_email: EmailStr
    client_phone: str | None = Field(default=None, max_length=20)
    notes: str | None = Field(default=None, max_length=2000)

    @field_validator("starts_at")
    @classmethod
    def must_be_timezone_aware_and_future(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            raise ValueError("starts_at debe incluir timezone (UTC offset)")
        if v <= datetime.now(timezone.utc):
            raise ValueError("starts_at debe ser en el futuro")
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
    # pending is set only on creation; admins transition to these states
    status: Literal["confirmed", "cancelled", "no_show", "completed"]
    notes: str | None = None
