import logging

import httpx

from app.core.config import settings
from app.models.database_models import Task

logger = logging.getLogger(__name__)


def send_result(task: Task) -> bool:
    payload = {"external_id": task.external_id, "result": task.result}

    if not settings.RESULT_URL:
        logger.info("Export skipped: RESULT_URL is empty: %s", payload)
        return True

    try:
        response = httpx.post(settings.RESULT_URL, json=payload, timeout=10)
    except httpx.HTTPError:
        return False

    return 200 <= response.status_code < 300
