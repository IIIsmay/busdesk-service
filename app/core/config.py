from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Настройки приложения, которые читаются из переменных окружения и файла .env.

    Важно:
        В .env могут быть лишние переменные (например POSTGRES_*), поэтому
        extra="ignore" — лишние ключи не приводят к ошибке.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "BusDesk API"
    app_version: str = "0.1.0"
    environment: str = "local"
    log_level: str = "INFO"

    database_url: str

    jwt_secret_key: str
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 14


@lru_cache
def get_settings() -> Settings:
    """
    Возвращает кэшированный объект настроек.

    Возвращает:
        Settings: Экземпляр настроек приложения.
    """
    return Settings()
