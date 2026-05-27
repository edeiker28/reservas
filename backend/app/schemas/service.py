import uuid
from decimal import Decimal
from pydantic import BaseModel


class ServiceCreate(BaseModel):
    name: str
    duration_min: int
    price: Decimal = Decimal("0")


class ServiceUpdate(BaseModel):
    name: str | None = None
    duration_min: int | None = None
    price: Decimal | None = None
    is_active: bool | None = None


class ServiceOut(BaseModel):
    id: uuid.UUID
    name: str
    duration_min: int
    price: Decimal
    is_active: bool

    model_config = {"from_attributes": True}
