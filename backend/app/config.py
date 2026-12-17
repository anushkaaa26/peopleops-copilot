"""Application configuration via Pydantic Settings."""
from __future__ import annotations

from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
POLICIES_DIR = DATA_DIR / "policies"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR.parent / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "PeopleOps Copilot"
    company_name: str = "Kaveri Digital Group"
    environment: str = "development"

    # LLM Adapter configuration
    llm_provider: str = "gemini"  # gemini | openai | anthropic | demo
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-5-haiku-latest"

    # Optional pgvector URL (local FAISS + BM25 fallback when empty)
    database_url: str = ""

    # Retrieval thresholds
    ask_hr_min_score: float = 0.28
    top_k_chunks: int = 5

    # Telegram Bot
    telegram_bot_token: str = ""

    # Paths
    data_dir: Path = DATA_DIR
    policies_dir: Path = POLICIES_DIR
    duckdb_path: Path = DATA_DIR / "hr_analytics.duckdb"
    audit_db_path: Path = DATA_DIR / "audit_ledger.db"
    resumes_path: Path = DATA_DIR / "resumes.json"
    courses_path: Path = DATA_DIR / "courses.json"
    eval_results_path: Path = DATA_DIR / "eval_results.json"

    # CORS
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000,*"

    @property
    def active_llm_mode(self) -> str:
        provider = self.llm_provider.lower().strip()
        if provider == "gemini" and self.gemini_api_key.strip():
            return "gemini"
        if provider == "openai" and self.openai_api_key.strip():
            return "openai"
        if provider == "anthropic" and self.anthropic_api_key.strip():
            return "anthropic"
        return "demo"


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.policies_dir.mkdir(parents=True, exist_ok=True)
    return settings
