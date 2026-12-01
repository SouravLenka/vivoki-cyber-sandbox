"""Application configuration loaded from environment variables."""
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Vivoki Cybersecurity Assessment Sandbox"
    database_url: str = "sqlite:///./data/vivoki.db"
    cors_origins: str = "http://localhost:3000"
    anthropic_api_key: str | None = None
    api_prefix: str = "/api/v1"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
