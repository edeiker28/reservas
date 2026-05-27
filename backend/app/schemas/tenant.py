import uuid
from pydantic import BaseModel


class TenantPublic(BaseModel):
    id: uuid.UUID
    slug: str
    name: str
    timezone: str
    plan: str

    model_config = {"from_attributes": True}
