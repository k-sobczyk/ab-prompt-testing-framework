"""Unit tests for Gemini API client."""

from unittest.mock import Mock, patch

import pytest

from app.lib.common.constants import GEMINI_2_0_FLASH_MODEL, GEMINI_FLASH_MODEL, GEMINI_PRO_MODEL
from app.lib.common.errors import EmptyResponseError, GeminiAPIError
from app.lib.services.gemini import GeminiClient


class TestGeminiClient:
    """Test suite for GeminiClient."""

    @patch('app.lib.services.gemini.genai.Client')
    def test_init_uses_adc(self, mock_client_class):
        """Test GeminiClient initialization uses ADC authentication."""
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        client = GeminiClient()

        assert client.flash_2_0_model_name == GEMINI_2_0_FLASH_MODEL
        assert client.flash_model_name == GEMINI_FLASH_MODEL
        assert client.pro_model_name == GEMINI_PRO_MODEL
        mock_client_class.assert_called_once_with(vertexai=True)

    @patch('app.lib.services.gemini.genai.Client')
    def test_init_with_explicit_params(self, mock_client_class):
        """Test GeminiClient initialization with explicit project/location."""
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        client = GeminiClient(project='test-project', location='us-central1')

        assert client.flash_model_name == GEMINI_FLASH_MODEL
        assert client.pro_model_name == GEMINI_PRO_MODEL
        mock_client_class.assert_called_once_with(vertexai=True, project='test-project', location='us-central1')

    @patch('app.lib.services.gemini.genai.Client')
    def test_generate_with_pro_success(self, mock_client_class):
        """Test successful content generation with Pro model."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.text = 'Generated pro content'
        mock_client.models.generate_content.return_value = mock_response
        mock_client_class.return_value = mock_client

        client = GeminiClient()

        result = client.generate_with_pro(
            prompt='Test prompt', system_instruction='Test instruction', temperature=0.5, max_tokens=1000
        )

        assert result == 'Generated pro content'
        mock_client.models.generate_content.assert_called_once()
        call_args = mock_client.models.generate_content.call_args
        assert call_args.kwargs['model'] == GEMINI_PRO_MODEL
        assert call_args.kwargs['contents'] == 'Test prompt'
        assert call_args.kwargs['config'].temperature == 0.5
        assert call_args.kwargs['config'].max_output_tokens == 1000
        assert call_args.kwargs['config'].system_instruction == 'Test instruction'
        assert call_args.kwargs['config'].thinking_config.thinking_budget == 0

    @patch('app.lib.services.gemini.genai.Client')
    def test_generate_with_pro_empty_response(self, mock_client_class):
        """Test Pro model handles empty response correctly."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.text = ''  # Empty text
        mock_client.models.generate_content.return_value = mock_response
        mock_client_class.return_value = mock_client

        client = GeminiClient()

        with pytest.raises(EmptyResponseError, match='Empty or invalid response'):
            client.generate_with_pro(prompt='Test prompt')

    @patch('app.lib.services.gemini.genai.Client')
    def test_generate_with_pro_empty_text(self, mock_client_class):
        """Test Pro model handles response with empty text."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.text = None  # None text
        mock_client.models.generate_content.return_value = mock_response
        mock_client_class.return_value = mock_client

        client = GeminiClient()

        with pytest.raises(EmptyResponseError, match='Empty or invalid response'):
            client.generate_with_pro(prompt='Test prompt')

    @patch('app.lib.services.gemini.genai.Client')
    def test_generate_with_pro_api_error(self, mock_client_class):
        """Test Pro model handles API errors correctly."""
        mock_client = Mock()
        mock_client.models.generate_content.side_effect = Exception('API connection failed')
        mock_client_class.return_value = mock_client

        client = GeminiClient()

        with pytest.raises(GeminiAPIError, match='Gemini Pro API error: API connection failed'):
            client.generate_with_pro(prompt='Test prompt')

    @patch('app.lib.services.gemini.genai.Client')
    def test_generate_with_pro_without_max_tokens(self, mock_client_class):
        """Test Pro model generation without max_tokens parameter."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.text = 'Generated content'
        mock_client.models.generate_content.return_value = mock_response
        mock_client_class.return_value = mock_client

        client = GeminiClient()

        result = client.generate_with_pro(prompt='Test prompt', temperature=0.7, max_tokens=None)

        assert result == 'Generated content'
        call_args = mock_client.models.generate_content.call_args
        assert call_args.kwargs['config'].max_output_tokens is None

    @pytest.mark.asyncio
    @patch('app.lib.services.gemini.genai.Client')
    async def test_generate_with_flash_async_success(self, mock_client_class):
        """Test successful async content generation with Flash model."""
        from unittest.mock import AsyncMock

        mock_client = Mock()
        mock_response = Mock()
        mock_response.text = 'Generated flash content'
        mock_client.aio.models.generate_content = AsyncMock(return_value=mock_response)
        mock_client_class.return_value = mock_client

        client = GeminiClient()

        result = await client.generate_with_flash_async(
            prompt='Test prompt', system_instruction='Test instruction', temperature=0.8, max_tokens=500
        )

        assert result == 'Generated flash content'
        mock_client.aio.models.generate_content.assert_called_once()
        call_args = mock_client.aio.models.generate_content.call_args
        assert call_args.kwargs['model'] == GEMINI_FLASH_MODEL
        assert call_args.kwargs['contents'] == 'Test prompt'
        assert call_args.kwargs['config'].temperature == 0.8
        assert call_args.kwargs['config'].thinking_config.thinking_budget == 0
        assert call_args.kwargs['config'].max_output_tokens == 500
        assert call_args.kwargs['config'].system_instruction == 'Test instruction'

    @pytest.mark.asyncio
    @patch('app.lib.services.gemini.genai.Client')
    async def test_generate_with_flash_async_empty_response(self, mock_client_class):
        """Test Flash async handles empty response correctly."""
        from unittest.mock import AsyncMock

        mock_client = Mock()
        mock_response = Mock()
        mock_response.text = ''  # Empty text
        mock_client.aio.models.generate_content = AsyncMock(return_value=mock_response)
        mock_client_class.return_value = mock_client

        client = GeminiClient()

        with pytest.raises(EmptyResponseError, match='Empty or invalid response'):
            await client.generate_with_flash_async(prompt='Test prompt')

    @pytest.mark.asyncio
    @patch('app.lib.services.gemini.genai.Client')
    async def test_generate_with_flash_async_api_error(self, mock_client_class):
        """Test Flash async handles API errors correctly."""
        from unittest.mock import AsyncMock

        mock_client = Mock()
        mock_client.aio.models.generate_content = AsyncMock(side_effect=Exception('Async API failed'))
        mock_client_class.return_value = mock_client

        client = GeminiClient()

        with pytest.raises(GeminiAPIError, match='Gemini Flash async API error: Async API failed'):
            await client.generate_with_flash_async(prompt='Test prompt')

    @pytest.mark.asyncio
    @patch('app.lib.services.gemini.genai.Client')
    async def test_generate_with_flash_async_without_system_instruction(self, mock_client_class):
        """Test Flash async works when no system instruction provided."""
        from unittest.mock import AsyncMock

        mock_client = Mock()
        mock_response = Mock()
        mock_response.text = 'Generated content'
        mock_client.aio.models.generate_content = AsyncMock(return_value=mock_response)
        mock_client_class.return_value = mock_client

        client = GeminiClient()

        result = await client.generate_with_flash_async(prompt='Test prompt', system_instruction=None)

        assert result == 'Generated content'
        mock_client.aio.models.generate_content.assert_called_once()
        call_args = mock_client.aio.models.generate_content.call_args
        assert call_args.kwargs['config'].system_instruction is None

    @patch('app.lib.services.gemini.genai.Client')
    def test_generate_with_pro_without_system_instruction(self, mock_client_class):
        """Test Pro model works without system instruction."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.text = 'Generated content'
        mock_client.models.generate_content.return_value = mock_response
        mock_client_class.return_value = mock_client

        client = GeminiClient()

        result = client.generate_with_pro(prompt='Test prompt', system_instruction=None)

        assert result == 'Generated content'
        mock_client.models.generate_content.assert_called_once()
        call_args = mock_client.models.generate_content.call_args
        assert call_args.kwargs['config'].system_instruction is None

    @patch('app.lib.services.gemini.genai.Client')
    def test_generate_with_pro_with_system_instruction(self, mock_client_class):
        """Test Pro model uses system instruction correctly."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.text = 'Generated content'
        mock_client.models.generate_content.return_value = mock_response
        mock_client_class.return_value = mock_client

        client = GeminiClient()

        result = client.generate_with_pro(prompt='Test prompt', system_instruction='Custom instruction')

        assert result == 'Generated content'
        mock_client.models.generate_content.assert_called_once()
        call_args = mock_client.models.generate_content.call_args
        assert call_args.kwargs['config'].system_instruction == 'Custom instruction'
