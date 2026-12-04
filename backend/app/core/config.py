"""configuration for codeaudit ai """
from __future__ import annotations

import secrets
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field , computed_field , model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """loads project config from .env"""

    model_config=SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )

    # application
    app_name: str = "CodeAudit AI"
    app_env: Literal["development", "staging", "production", "test"] = "development"
    app_debug: bool = False
    api_v1_prefix: str = "/api/v1"
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    streamlit_port: int = 8501
    backend_url: str = "http://localhost:8000"
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:8501", "http://127.0.0.1:8501"]
    )

    # security and auth 
    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 7
    encryption_key: str = ""
    mcp_approval_secret: str = ""

    # llm-groq
    groq_api_key: str = ""
    default_llm_model: str = "llama-3.1-8b-instant"
    alternative_llm_model: str = "llama-3.3-70b-versatile"
    llm_temperature: float = 0.1
    llm_max_tokens: int = 4096
    llm_timeout_seconds: int = 60
    max_context_tokens: int = 6000

    # LangSmith 
    langsmith_tracing: bool = False
    langsmith_endpoint: str = "https://api.smith.langchain.com"
    langsmith_api_key: str = ""
    langsmith_project: str = "codeaudit-ai"

    # database
    postgres_user: str = "codeaudit"
    postgres_password: str = ""
    postgres_db: str = "codeaudit"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    database_url: str = ""
    checkpointer_database_url: str = ""
    checkpointer_schema: str = "langgraph"
    db_pool_size: int = 10
    db_max_overflow: int = 20


    @model_validator(mode="after")
    def _validate_runtime_secrates(self) ->Settings:
        if self.app_env =="production":
            if not self.jwt_secret_key or not self.mcp_approval_secret:
                raise ValueError(
                    "JWT_SECRET_KEY andMCP_APPROVAL_SECRET must be set "
                )
            else:
                if not self.jwt_secret_key:
                    self.jwt_secret_key=secrets.token_urlsafe(32)
                if not self.mcp_approval_secret:
                    self.mcp_approval_secret=secrets.token_urlsafe(32)

            return self

    