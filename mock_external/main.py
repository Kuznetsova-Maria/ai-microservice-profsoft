from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="External API mock")

UNPROCESSED = [
    {"external_id": "ext_001", "input_text": "Отличный сервис, очень доволен!"},
    {"external_id": "ext_002", "input_text": "Ужасное обслуживание, не рекомендую."},
    {"external_id": "ext_003", "input_text": "Нормально, ничего особенного."},
]

received_results: list[dict] = []


class ProcessResult(BaseModel):
    external_id: str
    result: str


@app.get("/api/tasks/unprocessed")
def get_unprocessed():
    return UNPROCESSED


@app.post("/api/tasks/process-result")
def receive_result(payload: ProcessResult):
    received_results.append(payload.model_dump())
    return {"status": "ok"}


@app.get("/api/tasks/results")
def get_results():
    return received_results
