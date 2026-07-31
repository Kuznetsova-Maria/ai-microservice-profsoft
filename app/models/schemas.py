from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TaskCreate(BaseModel):
    external_id: str
    input_text: str


class TaskOut(BaseModel):
    id: int
    external_id: str
    status: str
    result: str | None
    input_text: str | None
    attempts: int
    error: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
