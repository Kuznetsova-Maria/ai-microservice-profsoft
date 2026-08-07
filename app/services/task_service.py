from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.database_models import Task


def create_task(db: Session, external_id: str, input_text: str) -> Task:
    existing = db.scalar(select(Task).where(Task.external_id == external_id))
    if existing:
        return existing

    task = Task(external_id=external_id, input_text=input_text, status="pending")
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def list_tasks(db: Session) -> list[Task]:
    stmt = select(Task).order_by(Task.created_at.desc())
    return list(db.scalars(stmt).all())


def claim_one_pending(db: Session) -> Task | None:
    stmt = (
        select(Task)
        .where(Task.status == "pending")
        .order_by(Task.created_at)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    task = db.scalar(stmt)
    if task is None:
        return None

    task.status = "processing"
    db.commit()
    db.refresh(task)
    return task


def mark_done(db: Session, task: Task, result: str) -> None:
    task.status = "done"
    task.result = result
    task.error = None
    db.commit()
    db.refresh(task)


def mark_failed_or_retry(db: Session, task: Task, error_msg: str) -> None:
    task.attempts += 1
    task.error = error_msg
    if task.attempts >= settings.MAX_ATTEMPTS:
        task.status = "failed"
    else:
        task.status = "pending"
    db.commit()
    db.refresh(task)


def list_done_for_export(db: Session) -> list[Task]:
    stmt = select(Task).where(Task.status == "done")
    return list(db.scalars(stmt).all())


def mark_sent(db: Session, task: Task) -> None:
    task.status = "sent"
    db.commit()
    db.refresh(task)


def reset_stuck(db: Session) -> int:
    cutoff = datetime.utcnow() - timedelta(minutes=settings.STUCK_MINUTES)
    stmt = select(Task).where(Task.status == "processing", Task.updated_at < cutoff)
    tasks = list(db.scalars(stmt).all())

    for task in tasks:
        task.status = "pending"

    if tasks:
        db.commit()

    return len(tasks)
