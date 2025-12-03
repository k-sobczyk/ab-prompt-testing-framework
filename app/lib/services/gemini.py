"""Google Gemini API Client - handles Gemini 2.0 Flash and 2.5 Pro models.

Authentication:
Google Cloud Application Default Credentials (ADC) - requires 'gcloud auth application-default login'
"""

from google import genai
from google.genai import types

from app.lib.common.constants import GEMINI_2_0_FLASH_MODEL, GEMINI_FLASH_MODEL, GEMINI_PRO_MODEL
from app.lib.common.errors import EmptyResponseError, GeminiAPIError


class GeminiClient:
    """Client for interacting with Google Gemini API.

    Uses Google Cloud Application Default Credentials (ADC) for authentication.
    Run 'gcloud auth application-default login' before using this client.
    """

    def __init__(self, project: str | None = None, location: str | None = None):
        """Initialize Gemini client with ADC authentication.

        Args:
            project: GCP project ID. If None, reads from GOOGLE_CLOUD_PROJECT env var.
            location: GCP location. If None, reads from GOOGLE_CLOUD_LOCATION env var.

        Requires:
            - Google Cloud SDK installed
            - Authenticated via 'gcloud auth application-default login'
            - Vertex AI API enabled in your GCP project
            - Environment variables: GOOGLE_CLOUD_PROJECT, GOOGLE_CLOUD_LOCATION (if not passed as params)
        """
        self.flash_2_0_model_name = GEMINI_2_0_FLASH_MODEL
        self.flash_model_name = GEMINI_FLASH_MODEL
        self.pro_model_name = GEMINI_PRO_MODEL

        # Initialize client with explicit params or environment variables
        if project and location:
            self._client = genai.Client(vertexai=True, project=project, location=location)
        else:
            # Falls back to GOOGLE_CLOUD_PROJECT and GOOGLE_CLOUD_LOCATION env vars
            self._client = genai.Client(vertexai=True)

    def _generate(
        self,
        model_name: str,
        prompt: str,
        system_instruction: str | None,
        temperature: float,
        max_tokens: int | None,
    ) -> str:
        """Internal method to generate content with any Gemini model."""
        # Build configuration with thinking_budget=0 for gemini-2.5 models
        # (not supported on gemini-2.0 models)
        config_kwargs = {
            'temperature': temperature,
            'system_instruction': system_instruction,
        }
        if max_tokens:
            config_kwargs['max_output_tokens'] = max_tokens

        # Set thinking_budget=0 for gemini-2.5 models
        if 'gemini-2.5' in model_name or 'gemini-pro' in model_name.lower():
            config_kwargs['thinking_config'] = types.ThinkingConfig(thinking_budget=0)

        config = types.GenerateContentConfig(**config_kwargs)

        # Generate content
        response = self._client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=config
        )

        if not response.text:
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
                prompt,
                system_instruction,
                temperature,
                max_tokens,
            )
        except EmptyResponseError:
            raise
        except Exception as e:
            raise GeminiAPIError(f'Gemini Pro API error: {str(e)}') from e

    def generate_with_flash_2_0(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:
        """Generate content using Gemini 2.0 Flash (experimental model)."""
        try:
            return self._generate(
                self.flash_2_0_model_name,
                prompt,
                system_instruction,
                temperature,
                max_tokens,
            )
        except EmptyResponseError:
            raise
        except Exception as e:
            raise GeminiAPIError(f'Gemini 2.0 Flash API error: {str(e)}') from e

    async def generate_with_flash_async(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:
        """Generate content using Gemini 2.5 Flash asynchronously."""
        try:
            # Build configuration with thinking_budget=0 for gemini-2.5 models
            config_kwargs = {
                'temperature': temperature,
                'system_instruction': system_instruction,
                'thinking_config': types.ThinkingConfig(thinking_budget=0),  # gemini-2.5 models
            }
            if max_tokens:
                config_kwargs['max_output_tokens'] = max_tokens

            config = types.GenerateContentConfig(**config_kwargs)

            # Use async client interface
            response = await self._client.aio.models.generate_content(
                model=self.flash_model_name,
                contents=prompt,
                config=config
            )

            if not response.text:
                raise EmptyResponseError(
                    'Empty or invalid response from Gemini API (possibly filtered by safety settings)'
                )

            return response.text
        except EmptyResponseError:
            raise
        except Exception as e:
            raise GeminiAPIError(f'Gemini Flash async API error: {str(e)}') from e

    async def generate_with_flash_2_0_async(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:
        """Generate content using Gemini 2.0 Flash asynchronously."""
        try:
            # Build configuration (NO thinking_budget for gemini-2.0 models)
            config_kwargs = {
                'temperature': temperature,
                'system_instruction': system_instruction,
            }
            if max_tokens:
                config_kwargs['max_output_tokens'] = max_tokens

            config = types.GenerateContentConfig(**config_kwargs)

            # Use async client interface
            response = await self._client.aio.models.generate_content(
                model=self.flash_2_0_model_name,
                contents=prompt,
                config=config
            )

            if not response.text:
                raise EmptyResponseError(
                    'Empty or invalid response from Gemini API (possibly filtered by safety settings)'
                )

            return response.text
        except EmptyResponseError:
            raise
        except Exception as e:
            raise GeminiAPIError(f'Gemini 2.0 Flash async API error: {str(e)}') from e

    def close(self):
        """Close the underlying client and release resources.

        Optional cleanup method. The client can also be used as a context manager.
        """
        if hasattr(self._client, 'close'):
            self._client.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit with automatic cleanup."""
        self.close()
        return False
