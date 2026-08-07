import logging
import uuid
from datetime import datetime, timedelta

from qdrant_client.models import PointStruct
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.database_models import Document
from app.services.chunking import split_text
from app.services.embeddings import embed_texts
from app.vector.qdrant_client import client as qdrant

logger = logging.getLogger(__name__)


def create_document(db: Session, source: str, text: str) -> Document:
    document = Document(source=source, text=text, status="idle")
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


def claim_one_idle(db: Session) -> Document | None:
    stmt = (
        select(Document)
        .where(Document.status == "idle")
        .order_by(Document.created_at)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    document = db.scalar(stmt)
    if document is None:
        return None

    document.status = "syncing"
    db.commit()
    db.refresh(document)
    return document


def mark_indexed(db: Session, document: Document) -> None:
    document.status = "indexed"
    document.error = None
    db.commit()
    db.refresh(document)


def mark_failed_or_retry(db: Session, document: Document, error_msg: str) -> None:
    document.attempts += 1
    document.error = error_msg
    if document.attempts >= settings.MAX_ATTEMPTS:
        document.status = "failed"
    else:
        document.status = "idle"
    db.commit()
    db.refresh(document)


def reset_stuck(db: Session) -> int:
    cutoff = datetime.utcnow() - timedelta(minutes=settings.STUCK_MINUTES)
    stmt = select(Document).where(Document.status == "syncing", Document.updated_at < cutoff)
    documents = list(db.scalars(stmt).all())

    for document in documents:
        document.status = "idle"

    if documents:
        db.commit()

    return len(documents)


def index_document(db: Session, document: Document) -> None:
    try:
        chunks = split_text(
            document.text or "",
            settings.CHUNK_SIZE,
            settings.CHUNK_OVERLAP,
        )
        if not chunks:
            mark_indexed(db, document)
            logger.info("Document indexed (empty text): id=%s", document.id)
            return

        vectors = embed_texts(chunks)
        points = [
            PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "text": chunk,
                    "source": document.source,
                    "doc_id": document.id,
                    "section": section,
                },
            )
            for section, (chunk, vector) in enumerate(zip(chunks, vectors))
        ]

        qdrant.upsert(collection_name=settings.COLLECTION, points=points)
        mark_indexed(db, document)
        logger.info(
            "Document indexed: id=%s source=%s chunks=%d",
            document.id,
            document.source,
            len(chunks),
        )
    except Exception as e:
        mark_failed_or_retry(db, document, str(e))
        logger.warning(
            "Document indexing failed: id=%s status=%s error=%s",
            document.id,
            document.status,
            e,
        )
