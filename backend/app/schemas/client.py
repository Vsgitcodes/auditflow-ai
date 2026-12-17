
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class ClientCreate(BaseModel):
    name: str
    industry: str | None = None

class ClientResponse(BaseModel):
    id: int
    name: str
    industry: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)