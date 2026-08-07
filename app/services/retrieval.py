from app.core.config import settings
from app.services.embeddings import embed_texts
from app.vector.qdrant_client import client as qdrant


def search(question: str, k: int) -> list[dict]:
    vectors = embed_texts([question])
    if not vectors:
        return []

    response = qdrant.query_points(
        collection_name=settings.COLLECTION,
        query=vectors[0],
        limit=k,
        with_payload=True,
    )

    return [
        {
            "id": point.id,
            "score": point.score,
            "payload": point.payload or {},
        }
        for point in response.points
    ]
