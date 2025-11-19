from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import BaseSettings, Field, validator


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_host: str = Field("0.0.0.0", env="APP_HOST")
    app_port: int = Field(8080, env="APP_PORT")
    basic_user: str = Field("dev", env="APP_BASIC_USER")
    basic_password: str = Field("devpass", env="APP_BASIC_PASSWORD")
    workspace_root: Path = Field(Path("/root/workspace"), env="APP_WORKSPACE_ROOT")

    class Config:
        env_file = None
        case_sensitive = False

    @validator("workspace_root", pre=True)
    def _validate_workspace(cls, value: Optional[str | Path]) -> Path:
        path = Path(value) if value is not None else Path("/root/workspace")
        path.mkdir(parents=True, exist_ok=True)
        return path.resolve()


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance."""

    return Settings()
