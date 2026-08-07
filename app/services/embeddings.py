import hashlib
import math

from app.ai.client import embed_client
from app.core.config import settings


def _mock_embedding(text: str, dim: int) -> list[float]:
    digest = hashlib.sha256(text.encode()).digest()
    values = [(digest[i % len(digest)] / 255.0) * 2 - 1 for i in range(dim)]
    norm = math.sqrt(sum(value * value for value in values)) or 1.0
    return [value / norm for value in values]


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    if settings.TEST_MODE:
        return [_mock_embedding(text, settings.EMBED_DIM) for text in texts]

    response = embed_client.embeddings.create(
        model=settings.EMBED_MODEL,
        input=texts,
    )
    return [item.embedding for item in response.data]
