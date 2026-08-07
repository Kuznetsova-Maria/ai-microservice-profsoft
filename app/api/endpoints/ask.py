from fastapi import APIRouter, HTTPException

from app.models.schemas import AskRequest, AskResponse
from app.services import rag_service

router = APIRouter(prefix="/ask", tags=["ask"])


@router.post("", response_model=AskResponse)
def ask(payload: AskRequest):
    try:
        return rag_service.answer(payload.question)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"RAG failed: {e}") from e
