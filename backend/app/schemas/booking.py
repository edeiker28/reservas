import uuid
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field


class BookingCreate(BaseModel):
    service_id: uuid.UUID
    staff_id: uuid.UUID
    # naive datetime: interpreted as local business time (tenant.timezone); aware = converted to UTC
    starts_at: datetime
    client_name: str = Field(..., min_length=1, max_length=200)
    client_email: EmailStr
    client_phone: str | None = Field(default=None, max_length=20)
    notes: str | None = Field(default=None, max_length=2000)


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
