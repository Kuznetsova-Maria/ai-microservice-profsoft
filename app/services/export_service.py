import logging

import httpx

from app.core.config import settings
from app.models.database_models import Task

logger = logging.getLogger(__name__)


def send_result(task: Task) -> bool:
    payload = {"external_id": task.external_id, "result": task.result}

    if settings.TEST_MODE or not settings.RESULT_URL:
        logger.info("Export skipped (TEST_MODE=%s, RESULT_URL=%r): %s", settings.TEST_MODE, settings.RESULT_URL, payload)
        return True

    try:
        response = httpx.post(settings.RESULT_URL, json=payload, timeout=10)
    except httpx.HTTPError:
        return False

    return 200 <= response.status_code < 300
