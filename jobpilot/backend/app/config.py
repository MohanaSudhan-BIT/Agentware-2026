from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    jobpilot_demo_mode: bool = True
    database_url: str = "sqlite:///./data/jobpilot.db"
    jobpilot_admin_password: str = ""
    jobpilot_session_secret: str = "change-me-in-production"
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = ""
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    jobpilot_schedule_cron: str = "0 */4 * * *"
    jobpilot_max_jobs_per_run: int = 20
    jobpilot_approval_ttl_hours: int = 24
    jobpilot_http_timeout: int = 10
    jobpilot_retry_limit: int = 3
    jobpilot_log_level: str = "INFO"
    jobpilot_disable_scheduler: bool = False
    vite_api_url: str = "http://127.0.0.1:8000"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    cross_site_cookies: bool = False

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def data_dir(self) -> Path:
        if self.database_url.startswith("sqlite:///"):
            raw = self.database_url.removeprefix("sqlite:///")
            path = Path(raw)
            if not path.is_absolute():
                path = Path.cwd() / path
            path.parent.mkdir(parents=True, exist_ok=True)
            return path.parent
        return Path.cwd() / "data"

    @property
    def ai_mode(self) -> Literal["openrouter", "openai", "demo"]:
        if self.openrouter_api_key:
            return "openrouter"
        if self.openai_api_key:
            return "openai"
        return "demo"

    @property
    def demo_mode(self) -> bool:
        return self.jobpilot_demo_mode


@lru_cache
def get_settings() -> Settings:
    return Settings()