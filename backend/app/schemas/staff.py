import uuid
from pydantic import BaseModel, EmailStr


class StaffCreate(BaseModel):
    name: str
    email: EmailStr | None = None


class StaffUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    is_active: bool | None = None


class StaffOut(BaseModel):
    id: uuid.UUID
    name: str
    email: str | None
    is_active: bool

    model_config = {"from_attributes": True}
