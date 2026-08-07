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


class DocumentCreate(BaseModel):
    source: str
    text: str


class DocumentOut(BaseModel):
    id: int
    source: str
    text: str
    status: str
    attempts: int
    error: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AskRequest(BaseModel):
    question: str


class SourceOut(BaseModel):
    source: str | None = None
    doc_id: int | None = None
    section: int | None = None
    text: str | None = None
    score: float | None = None


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceOut]
