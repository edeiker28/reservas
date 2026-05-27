import uuid
from datetime import time, date
from pydantic import BaseModel


class AvailabilityRuleCreate(BaseModel):
    staff_id: uuid.UUID
    day_of_week: int  # 0=Lunes ... 6=Domingo
    start_time: time
    end_time: time


class AvailabilityRuleOut(BaseModel):
    id: uuid.UUID
    staff_id: uuid.UUID
    day_of_week: int
    start_time: time
    end_time: time

    model_config = {"from_attributes": True}


class AvailabilityExceptionCreate(BaseModel):
    staff_id: uuid.UUID
    exception_date: date
    is_full_day: bool = True
    start_time: time | None = None
    end_time: time | None = None
    reason: str | None = None


class SlotOut(BaseModel):
    staff_id: uuid.UUID
    staff_name: str
    starts_at: str  # ISO 8601 en hora local del negocio
    ends_at: str
