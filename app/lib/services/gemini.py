"""Google Gemini API Client - handles Gemini 2.0 Flash and 2.5 Pro models.

Authentication:
Google Cloud Application Default Credentials (ADC) - requires 'gcloud auth application-default login'
"""

import google.generativeai as genai

from app.lib.common.constants import GEMINI_FLASH_MODEL, GEMINI_PRO_MODEL
from app.lib.common.errors import EmptyResponseError, GeminiAPIError


class GeminiClient:
    """Client for interacting with Google Gemini API.

    Uses Google Cloud Application Default Credentials (ADC) for authentication.
    Run 'gcloud auth application-default login' before using this client.
    """

    def __init__(self):
        """Initialize Gemini client with ADC authentication.

        Requires:
            - Google Cloud SDK installed
            - Authenticated via 'gcloud auth application-default login'
            - Generative AI API enabled in your GCP project
        """
        self.flash_model_name = GEMINI_FLASH_MODEL
        self.pro_model_name = GEMINI_PRO_MODEL

        # Configure genai to use ADC (api_key=None)
        genai.configure(api_key=None)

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
        """Generate content using Gemini 2.5 Flash asynchronously."""
        try:
            model = (
                genai.GenerativeModel(self.flash_model_name, system_instruction=system_instruction)
                if system_instruction
                else self.flash_model
            )

            generation_config = {'temperature': temperature}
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
