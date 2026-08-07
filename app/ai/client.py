from openai import OpenAI

from app.core.config import settings

client = OpenAI(
    api_key=settings.OPENAI_API_KEY,
    base_url=settings.OPENAI_BASE_URL,
    timeout=30,
)

embed_client = OpenAI(
    api_key=settings.EMBED_API_KEY or settings.OPENAI_API_KEY,
    base_url=settings.EMBED_BASE_URL,
    timeout=30,
)
