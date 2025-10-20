"""
Google Gemini API Client
Handles communication with Gemini 2.0 Flash and Gemini 2.5 Pro models.
"""

import os
from typing import Optional
import google.generativeai as genai
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    gemini_api_key: str
    gemini_flash_model: str = "gemini-2.0-flash-exp"
    gemini_pro_model: str = "gemini-2.5-pro-exp"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


class GeminiClient:
    """Client for interacting with Google Gemini API."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini client.

        Args:
            api_key: Google API key. If not provided, loads from environment.
        """
        if api_key:
            self.settings = type('obj', (object,), {
                'gemini_api_key': api_key,
                'gemini_flash_model': os.getenv('GEMINI_FLASH_MODEL', 'gemini-2.0-flash-exp'),
                'gemini_pro_model': os.getenv('GEMINI_PRO_MODEL', 'gemini-2.5-pro-exp')
            })()
        else:
            self.settings = Settings()

        # Configure Gemini API
        genai.configure(api_key=self.settings.gemini_api_key)

        # Initialize models
        self.flash_model = genai.GenerativeModel(self.settings.gemini_flash_model)
        self.pro_model = genai.GenerativeModel(self.settings.gemini_pro_model)

    def generate_with_flash(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate content using Gemini 2.0 Flash.

        Args:
            prompt: User prompt
            system_instruction: Optional system instruction
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens in response

        Returns:
            Generated text response
        """
        try:
            # Create model with system instruction if provided
            if system_instruction:
                model = genai.GenerativeModel(
                    self.settings.gemini_flash_model,
                    system_instruction=system_instruction
                )
            else:
                model = self.flash_model

            # Configure generation parameters
            generation_config = {
                "temperature": temperature,
            }
            if max_tokens:
                generation_config["max_output_tokens"] = max_tokens

            # Generate response
            response = model.generate_content(
                prompt,
                generation_config=generation_config
            )

            return response.text

        except Exception as e:
            raise Exception(f"Gemini Flash API error: {str(e)}")

    def generate_with_pro(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate content using Gemini 2.5 Pro (reasoning model).

        Args:
            prompt: User prompt
            system_instruction: Optional system instruction
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens in response

        Returns:
            Generated text response with reasoning
        """
        try:
            # Create model with system instruction if provided
            if system_instruction:
                model = genai.GenerativeModel(
                    self.settings.gemini_pro_model,
                    system_instruction=system_instruction
                )
            else:
                model = self.pro_model

            # Configure generation parameters
            generation_config = {
                "temperature": temperature,
            }
            if max_tokens:
                generation_config["max_output_tokens"] = max_tokens

            # Generate response
            response = model.generate_content(
                prompt,
                generation_config=generation_config
            )

            return response.text

        except Exception as e:
            raise Exception(f"Gemini Pro API error: {str(e)}")

    def test_connection(self) -> bool:
        """
        Test API connection.

        Returns:
            True if connection successful, False otherwise
        """
        try:
            self.generate_with_flash("test", temperature=0.0, max_tokens=10)
            return True
        except Exception:
            return False
