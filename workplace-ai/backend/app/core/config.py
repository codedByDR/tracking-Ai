"""
Application configuration using pydantic-settings.
All values are loaded from environment variables or .env file.
"""

from functools import lru_cache
from typing import Literal

from pydantic import AnyHttpUrl, PostgresDsn, RedisDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── Application ────────────────────────────────────────────────────────────
    APP_ENV: Literal["development", "staging", "production"] = "development"
    APP_SECRET_KEY: str
    APP_DEBUG: bool = False
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    APP_TITLE: str = "WorkplaceAI API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = (
        "Workplace Access & Resource Request Management System — REST API"
    )

    # ── Database ───────────────────────────────────────────────────────────────
    DATABASE_URL: PostgresDsn
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    # ── Keycloak ───────────────────────────────────────────────────────────────
    KEYCLOAK_URL: AnyHttpUrl
    KEYCLOAK_REALM: str
    KEYCLOAK_CLIENT_ID: str
    KEYCLOAK_CLIENT_SECRET: str
    KEYCLOAK_ALGORITHM: str = "RS256"

    # ── AI/LLM APIs ────────────────────────────────────────────────────────────
    GROQ_API_KEY: str = ""  # For LLM inference
    OPENAI_API_KEY: str = ""  # Fallback LLM
    ELEVEN_LABS_API_KEY: str = ""  # For text-to-speech

    @property
    def keycloak_jwks_uri(self) -> str:
        return (
            f"{self.KEYCLOAK_URL}/realms/{self.KEYCLOAK_REALM}"
            "/protocol/openid-connect/certs"
        )
    
    @property
    def has_llm_configured(self) -> bool:
        """Check if at least one LLM API key is configured"""
        return bool(self.GROQ_API_KEY or self.OPENAI_API_KEY)

    @property
    def keycloak_token_uri(self) -> str:
        return (
            f"{self.KEYCLOAK_URL}/realms/{self.KEYCLOAK_REALM}"
            "/protocol/openid-connect/token"
        )

    # ── Redis ──────────────────────────────────────────────────────────────────
    REDIS_URL: RedisDsn

    # ── AI / LLM (Groq) ───────────────────────────────────────────────────────
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_VISION_MODEL: str = "llama-3.2-11b-vision-preview"
    # Legacy OpenAI key (optional, kept for compatibility)
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_VISION_MODEL: str = "gpt-4o"
    LANGCHAIN_TRACING_V2: bool = False
    LANGCHAIN_API_KEY: str = ""
    LANGCHAIN_PROJECT: str = "workplace-ai"

    # ── Email ──────────────────────────────────────────────────────────────────
    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "WorkplaceAI <noreply@example.com>"

    # ── Frontend ───────────────────────────────────────────────────────────────
    FRONTEND_HOST: str = "0.0.0.0"
    FRONTEND_PORT: int = 8080
    BACKEND_API_URL: AnyHttpUrl = "http://localhost:8000"  # type: ignore[assignment]

    # ── ITSM ───────────────────────────────────────────────────────────────────
    ITSM_PROVIDER: Literal["servicenow", "jira"] = "servicenow"
    ITSM_BASE_URL: AnyHttpUrl = "https://example.service-now.com"  # type: ignore[assignment]
    ITSM_USERNAME: str = ""
    ITSM_PASSWORD: str = ""

    # ── SLA Defaults ──────────────────────────────────────────────────────────
    SLA_STANDARD_HOURS: int = 24
    SLA_URGENT_HOURS: int = 4

    # ── CORS ───────────────────────────────────────────────────────────────────
    CORS_ORIGINS: list[str] = ["http://localhost:8080", "http://localhost:3000"]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | list[str]) -> list[str]:
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings singleton."""
    return Settings()  # type: ignore[call-arg]


settings = get_settings()
