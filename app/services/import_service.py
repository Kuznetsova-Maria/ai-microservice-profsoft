import logging

import httpx
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.database_models import Task
from app.services import task_service

logger = logging.getLogger(__name__)


def import_from_api(db: Session) -> list[Task]:
    if not settings.API_URL:
        logger.warning("API_URL is empty, nothing to import")
        return []

    response = httpx.get(settings.API_URL, timeout=10)
    response.raise_for_status()

    items = response.json()
    if not isinstance(items, list):
        raise ValueError("API response must be a JSON array")

    tasks: list[Task] = []
    for item in items:
        task = task_service.create_task(
            db,
            external_id=item["external_id"],
            input_text=item["input_text"],
        )
        tasks.append(task)

    logger.info("Imported %d task(s) from %s", len(tasks), settings.API_URL)
    return tasks
