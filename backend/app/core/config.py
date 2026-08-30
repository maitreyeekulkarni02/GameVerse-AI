"""
Application configuration loaded from environment variables (.env).
All external integrations are OPTIONAL. The system is fully functional
in DEMO MODE with zero external API keys configured.
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    APP_NAME: str = "GameVerse AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "sqlite:///./data/gameverse.db"

    # JWT
    JWT_SECRET_KEY: str = "change_me_to_a_long_random_secret_in_production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # Optional AI provider
    AI_PROVIDER: str = "demo"  # "demo" or "ai"
    AI_API_KEY: str = ""

    # Optional video provider
    VIDEO_PROVIDER: str = "demo"  # "demo" or a real provider name
    VIDEO_API_KEY: str = ""

    # Optional sponsor configurations
    MONGO_URI: str = ""
    ELEVENLABS_API_KEY: str = ""
    N8N_WEBHOOK_URL: str = ""

    # Actian VectorAI DB
    # pip install actian-vectorai-client  |  import: actian_vectorai
    # Default gRPC port for Actian VectorAI DB is 6574
    ACTIAN_ENABLED: bool = False
    ACTIAN_CONNECTION_STRING: str = ""
    ACTIAN_DATABASE: str = ""
    ACTIAN_API_KEY: str = ""
    ACTIAN_HOST: str = "localhost:6574"
    ACTIAN_COLLECTION: str = "learning_memories"

    # CORS
    FRONTEND_URL: str = "http://localhost:5173"
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    @property
    def allowed_origins_list(self) -> List[str]:
        origins = [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]
        if self.FRONTEND_URL and self.FRONTEND_URL not in origins:
            origins.append(self.FRONTEND_URL)
        return origins

    @property
    def ai_enabled(self) -> bool:
        return self.AI_PROVIDER.lower() == "ai" and bool(self.AI_API_KEY)

    @property
    def video_provider_enabled(self) -> bool:
        return self.VIDEO_PROVIDER.lower() != "demo" and bool(self.VIDEO_API_KEY)


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
