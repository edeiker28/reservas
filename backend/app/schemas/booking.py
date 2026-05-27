import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr


class BookingCreate(BaseModel):
    service_id: uuid.UUID
    staff_id: uuid.UUID
    starts_at: datetime  # cliente envía en hora local del negocio (naive)
    client_name: str
    client_email: EmailStr
    client_phone: str | None = None
    notes: str | None = None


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
    status: str  # confirmed | cancelled | no_show | completed
    notes: str | None = None
