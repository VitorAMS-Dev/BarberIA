from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "postgresql+psycopg://barberia:barberia@localhost:5432/barberia"
    app_name: str = "BarberIA"


@lru_cache
def get_settings() -> Settings:
    return Settings()
