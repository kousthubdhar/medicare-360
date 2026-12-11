"""Application settings, loaded from environment variables / .env file."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

INSECURE_DEFAULT_SECRET = "change-me-in-production"


class Settings(BaseSettings):
    # Looks for .env in the repo root (when running from backend/) and in backend/.
    model_config = SettingsConfigDict(env_file=("../.env", ".env"), extra="ignore")

    app_name: str = "Medicare 360"
    environment: str = "development"  # development | production

    database_url: str = "postgresql+psycopg2://medicare:medicare@localhost:5432/medicare360"
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret_key: str = INSECURE_DEFAULT_SECRET
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    cookie_secure: bool = False  # MUST be True behind HTTPS in production

    cors_origins: str = "http://localhost:5173"

    max_failed_logins: int = 5
    lockout_minutes: int = 15

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
