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

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
