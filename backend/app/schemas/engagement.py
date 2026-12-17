
from pydantic import BaseModel, ConfigDict
from datetime import date

class EngagementCreate(BaseModel):
    client_id: int
    name: str
    period_start: date | None = None
    period_end: date | None = None

class EngagementStatusUpdate(BaseModel):
    status: str

class EngagementResponse(BaseModel):
    id: int
    client_id: int
    name: str
    period_start: date | None
    period_end: date | None
    status: str

    model_config = ConfigDict(from_attributes=True)