from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    API_URL: str
    RESULT_URL: str

    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: str = "https://api.groq.com/openai/v1"
    MODEL: str = "llama-3.1-8b-instant"
    PROMPT: str = (
        "Определи тональность отзыва. "
        "Ответь строго одним словом: positive, negative или neutral."
    )
    TEST_MODE: bool = False
    MAX_ATTEMPTS: int = 3
    POLL_INTERVAL: int = 5
    STUCK_MINUTES: int = 5
    RUN_WORKER: bool = True

    EMBED_API_KEY: str = ""
    EMBED_BASE_URL: str = "https://api.openai.com/v1"
    EMBED_MODEL: str = "text-embedding-3-small"
    EMBED_DIM: int = 1536
    CHAT_MODEL: str = "llama-3.1-8b-instant"
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 75
    TOP_K: int = 5
    QDRANT_URL: str = "http://qdrant:6333"
    COLLECTION: str = "docs"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
