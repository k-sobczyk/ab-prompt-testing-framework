"""Google Gemini API Client - handles Gemini 2.0 Flash and 2.5 Pro models.

Authentication methods (in order of precedence):
1. Direct API key passed to __init__
2. GEMINI_API_KEY from .env file
3. Google Cloud Application Default Credentials (ADC)
"""

import google.generativeai as genai

from app.lib.common.constants import GEMINI_FLASH_MODEL, GEMINI_PRO_MODEL
from app.lib.common.errors import EmptyResponseError, GeminiAPIError
from app.lib.common.settings import Settings


class GeminiClient:
    """Client for interacting with Google Gemini API.

    Supports two authentication methods:
    1. API Key - Direct authentication via GEMINI_API_KEY
    2. ADC - Google Cloud Application Default Credentials (gcloud auth application-default login)
    """

    def __init__(self, api_key: str | None = None):
        """Initialize Gemini client.

        Args:
            api_key: Optional API key. If not provided, tries to load from Settings,
                    then falls back to Google Cloud ADC.

        Authentication priority:
        1. api_key parameter (if provided)
        2. GEMINI_API_KEY from .env file (via Settings)
        3. Google Cloud ADC (if gcloud auth application-default login was run)
        """
        # Try to get API key from parameter or settings
        if api_key:
            self.api_key = api_key
            self.use_adc = False
        else:
            settings = Settings()  # type: ignore
            self.api_key = settings.gemini_api_key
            self.use_adc = self.api_key is None

        self.flash_model_name = GEMINI_FLASH_MODEL
        self.pro_model_name = GEMINI_PRO_MODEL

        # Configure genai with API key or ADC
        if self.use_adc:
            # When api_key is None, genai will automatically use ADC
            genai.configure(api_key=None)
        else:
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
