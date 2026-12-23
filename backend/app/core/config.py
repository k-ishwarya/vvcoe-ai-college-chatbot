from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    APP_ENV: str = "development"
    APP_NAME: str = "VVCOE AI College Chatbot"
    APP_VERSION: str = "1.0.0"

    DATABASE_URL: str = "postgresql://user:password@localhost:5432/vvcoe_chatbot"

    JWT_SECRET: str = "your-super-secret-jwt-key-change-this-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    ADMIN_DEFAULT_EMAIL: str = "admin@vvcoe.org"
    ADMIN_DEFAULT_PASSWORD: Optional[str] = None

    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-flash-latest"

    MAX_UPLOAD_SIZE_MB: int = 10

    CRAWL_BASE_URL: str = "https://www.vvcoe.org/"
    CRAWL_MAX_PAGES: int = 100
    CRAWL_MAX_DEPTH: int = 3
    CRAWL_DELAY_SECONDS: float = 1.0

    RAG_TOP_K: int = 4
    RAG_SIMILARITY_THRESHOLD: float = 0.3

    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    VECTOR_STORE_PATH: str = "./vector_store"
    RAW_DATA_PATH: str = "./data/raw"
    PROCESSED_DATA_PATH: str = "./data/processed"

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.strip().lower() == "production"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
