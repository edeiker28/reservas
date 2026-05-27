import uuid
from decimal import Decimal
from pydantic import BaseModel, field_serializer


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

    @field_serializer("price")
    def serialize_price(self, value: Decimal) -> str:
        # Normalize to remove trailing zeros (e.g. 9000.00 -> "9000", 15000.50 -> "15000.5")
        normalized = value.normalize()
        # Avoid scientific notation for large round numbers (e.g. 1E+4 -> "10000")
        sign, digits, exp = normalized.as_tuple()
        if exp >= 0:
            return str(int(normalized))
        return str(normalized)
