from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Authentication methods (in order of precedence):
    1. GEMINI_API_KEY - Direct API key from .env file
    2. Google Cloud ADC - Application Default Credentials (gcloud auth application-default login)
    """

    gemini_api_key: str | None = None

    @field_validator('gemini_api_key')
    @classmethod
    def validate_api_key(cls, v: str | None) -> str | None:
        """Validate that API key is not empty if provided."""
        if v is not None and len(v.strip()) == 0:
            raise ValueError('GEMINI_API_KEY cannot be empty string (use None or remove from .env to use ADC)')
        return v.strip() if v else None

    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')
