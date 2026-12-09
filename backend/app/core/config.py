"""Application configuration loaded from the environment and ``.env``."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings.

    Every field can be overridden by an environment variable of the same name
    (case-insensitive), e.g. ``ALLOWED_ORIGINS``. Values in ``.env`` are loaded
    automatically, which keeps secrets out of the source tree.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Khoj API"
    app_env: str = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    # NoDecode keeps pydantic-settings from forcing JSON parsing, so a plain
    # comma-separated value in .env works too.
    allowed_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://localhost:5173",
            "http://127.0.0.1:3000",
        ]
    )
    chrome_extension_origin_regex: str = r"^chrome-extension://[a-z0-9]+$"

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def _parse_allowed_origins(cls, value: object) -> object:
        """Accept ``a,b``, ``["a", "b"]``, or a real list."""
        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                return []
            if raw.startswith("["):
                return json.loads(raw)
            return [item.strip() for item in raw.split(",") if item.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings instance (parsed once)."""
    return Settings()
