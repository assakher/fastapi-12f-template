from __future__ import annotations

from typing import ClassVar, Literal
from zoneinfo import ZoneInfo

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

type LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL", 10, 20, 30, 40, 50]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        case_sensitive=True,
        env_file=".env",
        env_file_encoding="utf-8",
        frozen=True,
    )
    SERVICE_NAME: ClassVar[str] = "{{ cookiecutter.project_slug }}"

    TIMEZONE: ZoneInfo = ZoneInfo("UTC")
    LOG_LEVEL: LogLevel = "INFO"
    JSON_LOGS: bool = True
    DEBUG: bool = False
    {% if cookiecutter.include_db %}

    PG_HOST: str
    PG_PORT: int = 5432
    PG_DATABASE: str = "{{ cookiecutter.project_slug }}"
    PG_USER: str
    PG_PASSWORD: SecretStr
    PG_PRE_PING: bool = True
    PG_POOL_SIZE: int = 10
    PG_POOL_MAX_OVERFLOW: int = 10
    PG_POOL_RECYCLE: int = 600
    PG_POOL_TIMEOUT: int = 30

    DISPOSE_ENGINE_TASK: ClassVar[str] = "DISPOSE_ENGINE_TASK"
    {% endif %}

    @field_validator("TIMEZONE", mode="before")
    @classmethod
    def convert_to_zone_info(cls, v: str | ZoneInfo) -> ZoneInfo:
        if isinstance(v, str):
            v = ZoneInfo(v)
        return v
    {% if cookiecutter.include_db %}

    @property
    def postgresql_dsn(self) -> str:
        return f"postgres+psycopg://{self.PG_HOST}:{self.PG_PORT}/{self.PG_DATABASE}?user={self.PG_USER}&password={self.PG_PASSWORD.get_secret_value()}"
    {% endif %}

SETTINGS = Settings()
