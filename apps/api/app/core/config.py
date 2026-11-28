from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_API_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    database_url: str = "postgresql://postgres:postgres@localhost:5432/atmosai"

    model_config = SettingsConfigDict(
        env_file=_API_ROOT / ".env",
        extra="ignore",
    )


settings = Settings()
