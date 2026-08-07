import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import settings
from app.db.database import SessionLocal
from app.services.ai_service import classify
from app.services.export_service import send_result
from app.services import index_service, task_service

logger = logging.getLogger(__name__)


def process_pending() -> None:
    db = SessionLocal()
    try:
        task = task_service.claim_one_pending(db)
        if task is None:
            return

        logger.info(
            "Task claimed for processing: id=%s external_id=%s",
            task.id,
            task.external_id,
        )
        try:
            result = classify(task.input_text or "")
            task_service.mark_done(db, task, result)
            logger.info(
                "Task status changed to done: id=%s external_id=%s result=%s",
                task.id,
                task.external_id,
                result,
            )
        except Exception as e:
            task_service.mark_failed_or_retry(db, task, str(e))
            logger.warning(
                "Task processing failed: id=%s external_id=%s status=%s error=%s",
                task.id,
                task.external_id,
                task.status,
                e,
            )
    finally:
        db.close()


def export_done() -> None:
    db = SessionLocal()
    try:
        tasks = task_service.list_done_for_export(db)
        for task in tasks:
            try:
                if send_result(task):
                    task_service.mark_sent(db, task)
                    logger.info(
                        "Task status changed to sent: id=%s external_id=%s",
                        task.id,
                        task.external_id,
                    )
            except Exception as e:
                logger.exception(
                    "Export failed for task id=%s external_id=%s: %s",
                    task.id,
                    task.external_id,
                    e,
                )
    finally:
        db.close()


def reset_stuck_job() -> None:
    db = SessionLocal()
    try:
        count = task_service.reset_stuck(db)
        if count > 0:
            logger.info("Reset %d stuck task(s) from processing to pending", count)
    finally:
        db.close()


def index_idle_documents() -> None:
    db = SessionLocal()
    try:
        document = index_service.claim_one_idle(db)
        if document is None:
            return

        logger.info(
            "Document claimed for indexing: id=%s source=%s",
            document.id,
            document.source,
        )
        index_service.index_document(db, document)
    finally:
        db.close()


def reset_stuck_documents_job() -> None:
    db = SessionLocal()
    try:
        count = index_service.reset_stuck(db)
        if count > 0:
            logger.info("Reset %d stuck document(s) from syncing to idle", count)
    finally:
        db.close()


def start_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        process_pending,
        "interval",
        seconds=settings.POLL_INTERVAL,
        id="process_pending",
    )
    scheduler.add_job(
        export_done,
        "interval",
        seconds=settings.POLL_INTERVAL,
        id="export_done",
    )
    scheduler.add_job(
        reset_stuck_job,
        "interval",
        seconds=60,
        id="reset_stuck",
    )
    scheduler.add_job(
        index_idle_documents,
        "interval",
        seconds=settings.POLL_INTERVAL,
        id="index_idle_documents",
    )
    scheduler.add_job(
        reset_stuck_documents_job,
        "interval",
        seconds=60,
        id="reset_stuck_documents",
    )
    scheduler.start()
    logger.info(
        "Scheduler started: process_pending/export_done/index_idle_documents every %ss, "
        "reset_stuck every 60s",
        settings.POLL_INTERVAL,
    )
    return scheduler
