from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    postgres_user: str = "ucr"
    postgres_password: str = "ucr"
    postgres_db: str = "ucr"
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    app_name: str = "UCR API"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    # ── Auth ──────────────────────────────────────────────────────────────────
    jwt_secret_key: str = "dev-insecure-change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 720  # 12 hours

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def sync_database_url(self) -> str:
        """Synchronous URL used only by Alembic env.py via asyncio."""
        return self.database_url


@lru_cache
def get_settings() -> Settings:
    return Settings()
