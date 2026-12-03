"""Настройки приложения из переменных окружения."""

from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Читает настройки из env. Секреты передаются только через .env / окружение."""

    model_config = SettingsConfigDict(extra="ignore")

    database_url: str = "postgresql+asyncpg://giss@localhost:5432/giss"
    secret_key: SecretStr | None = None
    files_dir: Path = Path("data/files")
    tiles_dir: Path = Path("data/tiles")
    session_idle_hours: int = 12


@lru_cache
def get_settings() -> Settings:
    return Settings()
