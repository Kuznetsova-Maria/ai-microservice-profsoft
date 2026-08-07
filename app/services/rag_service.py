from app.ai.client import client
from app.core.config import settings
from app.services.retrieval import search

SYSTEM_PROMPT = (
    "Отвечай ТОЛЬКО на основе предоставленного контекста. "
    "Если в контексте нет информации для ответа — прямо скажи об этом. "
    "Обязательно укажи источник (source) при ответе."
)


def _build_context(points: list[dict]) -> str:
    parts: list[str] = []
    for index, point in enumerate(points, start=1):
        payload = point["payload"]
        parts.append(
            f"[{index}] source={payload.get('source')}, "
            f"doc_id={payload.get('doc_id')}, section={payload.get('section')}\n"
            f"{payload.get('text', '')}"
        )
    return "\n\n".join(parts)


def _extract_sources(points: list[dict]) -> list[dict]:
    sources: list[dict] = []
    seen: set[tuple] = set()

    for point in points:
        payload = point["payload"]
        key = (payload.get("source"), payload.get("doc_id"), payload.get("section"))
        if key in seen:
            continue
        seen.add(key)
        sources.append(
            {
                "source": payload.get("source"),
                "doc_id": payload.get("doc_id"),
                "section": payload.get("section"),
                "text": payload.get("text"),
                "score": point["score"],
            }
        )

    return sources


def answer(question: str) -> dict:
    points = search(question, settings.TOP_K)
    context = _build_context(points)
    sources = _extract_sources(points)

    if settings.TEST_MODE:
        if not sources:
            return {
                "answer": "В предоставленном контексте нет информации для ответа на этот вопрос.",
                "sources": sources,
            }
        top = sources[0]
        return {
            "answer": (
                f"По контексту (источник: {top.get('source')}): "
                f"{top.get('text', '')}"
            ),
            "sources": sources,
        }

    response = client.chat.completions.create(
        model=settings.CHAT_MODEL or settings.MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Контекст:\n{context}\n\nВопрос: {question}",
            },
        ],
        temperature=0,
    )

    return {
        "answer": response.choices[0].message.content or "",
        "sources": sources,
    }
