"""Google Gemini API Client - handles Gemini 2.0 Flash and 2.5 Pro models."""

import google.generativeai as genai

from app.lib.common.constants import GEMINI_FLASH_MODEL, GEMINI_PRO_MODEL
from app.lib.common.errors import EmptyResponseError, GeminiAPIError
from app.lib.common.settings import Settings


class GeminiClient:
    """Client for interacting with Google Gemini API."""

    def __init__(self, api_key: str | None = None):
        """Initialize Gemini client with API key (from param or environment)."""
        if api_key:
            self.api_key = api_key
        else:
            settings = Settings()  # type: ignore
            self.api_key = settings.gemini_api_key

        self.flash_model_name = GEMINI_FLASH_MODEL
        self.pro_model_name = GEMINI_PRO_MODEL

        genai.configure(api_key=self.api_key)
        self.flash_model = genai.GenerativeModel(self.flash_model_name)
        self.pro_model = genai.GenerativeModel(self.pro_model_name)

    def _generate(
        self,
        model_name: str,
        cached_model: genai.GenerativeModel,
        prompt: str,
        system_instruction: str | None,
        temperature: float,
        max_tokens: int | None,
    ) -> str:
        """Internal method to generate content with any Gemini model."""
        model = (
            genai.GenerativeModel(model_name, system_instruction=system_instruction)
            if system_instruction
            else cached_model
        )

        generation_config = {'temperature': temperature}
        if max_tokens:
            generation_config['max_output_tokens'] = max_tokens

        response = model.generate_content(prompt, generation_config=generation_config)  # type: ignore

        if not hasattr(response, 'text') or not response.text:
            raise EmptyResponseError('Empty or invalid response from Gemini API (possibly filtered by safety settings)')

        return response.text

    def generate_with_pro(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:
        """Generate content using Gemini 2.5 Pro (reasoning model)."""
        try:
            return self._generate(
                self.pro_model_name,
                self.pro_model,
                prompt,
                system_instruction,
                temperature,
                max_tokens,
            )
        except EmptyResponseError:
            raise
        except Exception as e:
            raise GeminiAPIError(f'Gemini Pro API error: {str(e)}') from e

    async def generate_with_flash_async(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:
        """Generate content using Gemini 2.5 Flash asynchronously with thinking_budget=0."""
        try:
            model = (
                genai.GenerativeModel(self.flash_model_name, system_instruction=system_instruction)
                if system_instruction
                else self.flash_model
            )

            generation_config = {
                'temperature': temperature,
                'thinking_budget': 0,  # Disable reasoning tokens for flash model
            }
            if max_tokens:
                generation_config['max_output_tokens'] = max_tokens

            response = await model.generate_content_async(prompt, generation_config=generation_config)  # type: ignore

            if not hasattr(response, 'text') or not response.text:
                raise EmptyResponseError(
                    'Empty or invalid response from Gemini API (possibly filtered by safety settings)'
                )

            return response.text
        except EmptyResponseError:
            raise
        except Exception as e:
            raise GeminiAPIError(f'Gemini Flash async API error: {str(e)}') from e
