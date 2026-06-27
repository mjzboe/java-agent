from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@postgres:5432/rag_interview"
    REDIS_URL: str = "redis://redis:6379/0"
    XUNFEI_API_KEY: str = ""
    XUNFEI_BASE_URL: str = "https://maas-coding-api.cn-huabei-1.xf-yun.com/v2"
    LLM_MODEL: str = "glm-5.1"
    JWT_SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 24
    DASHSCOPE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
