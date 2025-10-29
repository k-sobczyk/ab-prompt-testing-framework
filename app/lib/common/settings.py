from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    gemini_api_key: str

    @field_validator('gemini_api_key')
    @classmethod
    def validate_api_key(cls, v: str) -> str:
        """Validate that API key is not empty."""
        if not v or len(v.strip()) == 0:
            raise ValueError('GEMINI_API_KEY cannot be empty')
        return v.strip()

    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')
