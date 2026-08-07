from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from app.core.config import settings

client = QdrantClient(url=settings.QDRANT_URL)


def ensure_collection() -> None:
    existing = {c.name for c in client.get_collections().collections}
    if settings.COLLECTION in existing:
        return

    client.create_collection(
        collection_name=settings.COLLECTION,
        vectors_config=VectorParams(size=settings.EMBED_DIM, distance=Distance.COSINE),
    )
