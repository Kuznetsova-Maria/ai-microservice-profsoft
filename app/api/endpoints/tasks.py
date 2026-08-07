import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.schemas import TaskCreate, TaskOut
from app.services import import_service, task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    task = task_service.create_task(db, payload.external_id, payload.input_text)
    return task


@router.post("/import", response_model=list[TaskOut])
def import_tasks(db: Session = Depends(get_db)):
    try:
        return import_service.import_from_api(db)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Import failed: {e}") from e


@router.get("", response_model=list[TaskOut])
def get_tasks(db: Session = Depends(get_db)):
    return task_service.list_tasks(db)
