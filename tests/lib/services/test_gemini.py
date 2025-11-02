"""Unit tests for Gemini API client."""

from unittest.mock import Mock, patch

import pytest

from app.lib.common.constants import GEMINI_FLASH_MODEL, GEMINI_PRO_MODEL
from app.lib.common.errors import EmptyResponseError, GeminiAPIError
from app.lib.services.gemini import GeminiClient


class TestGeminiClient:
    """Test suite for GeminiClient."""

    @patch('app.lib.services.gemini.genai')
    @patch('app.lib.services.gemini.Settings')
    def test_init_with_api_key(self, mock_settings, mock_genai):
        """Test GeminiClient initialization with explicit API key."""
        client = GeminiClient(api_key='test-key-123')

        assert client.api_key == 'test-key-123'
        assert client.flash_model_name == GEMINI_FLASH_MODEL
        assert client.pro_model_name == GEMINI_PRO_MODEL
        mock_genai.configure.assert_called_once_with(api_key='test-key-123')

    @patch('app.lib.services.gemini.genai')
    @patch('app.lib.services.gemini.Settings')
    def test_init_without_api_key_uses_settings(self, mock_settings, mock_genai):
        """Test GeminiClient initialization without API key uses Settings."""
        mock_settings_instance = Mock()
        mock_settings_instance.gemini_api_key = 'settings-key-456'
        mock_settings.return_value = mock_settings_instance

        client = GeminiClient()

        assert client.api_key == 'settings-key-456'
        mock_genai.configure.assert_called_once_with(api_key='settings-key-456')

    @patch('app.lib.services.gemini.genai')
    def test_generate_with_pro_success(self, mock_genai):
        """Test successful content generation with Pro model."""
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = 'Generated pro content'
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        mock_genai.configure = Mock()

        client = GeminiClient(api_key='test-key')
        client.pro_model = mock_model

        result = client.generate_with_pro(
            prompt='Test prompt', system_instruction='Test instruction', temperature=0.5, max_tokens=1000
        )

        assert result == 'Generated pro content'
        mock_model.generate_content.assert_called_once()
        call_args = mock_model.generate_content.call_args
        assert call_args[0][0] == 'Test prompt'
        assert call_args[1]['generation_config']['temperature'] == 0.5
        assert call_args[1]['generation_config']['max_output_tokens'] == 1000

    @patch('app.lib.services.gemini.genai')
    def test_generate_with_pro_empty_response(self, mock_genai):
        """Test Pro model handles empty response correctly."""
        mock_model = Mock()
        mock_response = Mock(spec=[])  # Response without text attribute
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        mock_genai.configure = Mock()

        client = GeminiClient(api_key='test-key')
        client.pro_model = mock_model

        with pytest.raises(EmptyResponseError, match='Empty or invalid response'):
            client.generate_with_pro(prompt='Test prompt')

    @patch('app.lib.services.gemini.genai')
    def test_generate_with_pro_empty_text(self, mock_genai):
        """Test Pro model handles response with empty text."""
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = ''
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        mock_genai.configure = Mock()

        client = GeminiClient(api_key='test-key')
        client.pro_model = mock_model

        with pytest.raises(EmptyResponseError, match='Empty or invalid response'):
            client.generate_with_pro(prompt='Test prompt')

    @patch('app.lib.services.gemini.genai')
    def test_generate_with_pro_api_error(self, mock_genai):
        """Test Pro model handles API errors correctly."""
        mock_model = Mock()
        mock_model.generate_content.side_effect = Exception('API connection failed')
        mock_genai.GenerativeModel.return_value = mock_model
        mock_genai.configure = Mock()

        client = GeminiClient(api_key='test-key')
        client.pro_model = mock_model

        with pytest.raises(GeminiAPIError, match='Gemini Pro API error: API connection failed'):
            client.generate_with_pro(prompt='Test prompt')

    @patch('app.lib.services.gemini.genai')
    def test_generate_with_pro_without_max_tokens(self, mock_genai):
        """Test Pro model generation without max_tokens parameter."""
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = 'Generated content'
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        mock_genai.configure = Mock()

        client = GeminiClient(api_key='test-key')
        client.pro_model = mock_model

        result = client.generate_with_pro(prompt='Test prompt', temperature=0.7, max_tokens=None)

        assert result == 'Generated content'
        call_args = mock_model.generate_content.call_args
        assert 'max_output_tokens' not in call_args[1]['generation_config']

    @pytest.mark.asyncio
    @patch('app.lib.services.gemini.genai')
    async def test_generate_with_flash_async_success(self, mock_genai):
        """Test successful async content generation with Flash model."""
        from unittest.mock import AsyncMock

        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = 'Generated flash content'
        mock_model.generate_content_async = AsyncMock(return_value=mock_response)
        mock_genai.GenerativeModel.return_value = mock_model
        mock_genai.configure = Mock()

        client = GeminiClient(api_key='test-key')
        client.flash_model = mock_model

        result = await client.generate_with_flash_async(
            prompt='Test prompt', system_instruction='Test instruction', temperature=0.8, max_tokens=500
        )

        assert result == 'Generated flash content'
        mock_model.generate_content_async.assert_called_once()
        call_args = mock_model.generate_content_async.call_args
        assert call_args[0][0] == 'Test prompt'
        assert call_args[1]['generation_config']['temperature'] == 0.8
        assert call_args[1]['generation_config']['thinking_budget'] == 0
        assert call_args[1]['generation_config']['max_output_tokens'] == 500

    @pytest.mark.asyncio
    @patch('app.lib.services.gemini.genai')
    async def test_generate_with_flash_async_empty_response(self, mock_genai):
        """Test Flash async handles empty response correctly."""
        from unittest.mock import AsyncMock

        mock_model = Mock()
        mock_response = Mock(spec=[])  # Response without text attribute
        mock_model.generate_content_async = AsyncMock(return_value=mock_response)
        mock_genai.GenerativeModel.return_value = mock_model
        mock_genai.configure = Mock()

        client = GeminiClient(api_key='test-key')
        client.flash_model = mock_model

        with pytest.raises(EmptyResponseError, match='Empty or invalid response'):
            await client.generate_with_flash_async(prompt='Test prompt')

    @pytest.mark.asyncio
    @patch('app.lib.services.gemini.genai')
    async def test_generate_with_flash_async_api_error(self, mock_genai):
        """Test Flash async handles API errors correctly."""
        from unittest.mock import AsyncMock

        mock_model = Mock()
        mock_model.generate_content_async = AsyncMock(side_effect=Exception('Async API failed'))
        mock_genai.GenerativeModel.return_value = mock_model
        mock_genai.configure = Mock()

        client = GeminiClient(api_key='test-key')
        client.flash_model = mock_model

        with pytest.raises(GeminiAPIError, match='Gemini Flash async API error: Async API failed'):
            await client.generate_with_flash_async(prompt='Test prompt')

    @pytest.mark.asyncio
    @patch('app.lib.services.gemini.genai')
    async def test_generate_with_flash_async_without_system_instruction(self, mock_genai):
        """Test Flash async uses cached model when no system instruction."""
        from unittest.mock import AsyncMock

        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = 'Generated content'
        mock_model.generate_content_async = AsyncMock(return_value=mock_response)
        mock_genai.GenerativeModel.return_value = mock_model
        mock_genai.configure = Mock()

        client = GeminiClient(api_key='test-key')
        client.flash_model = mock_model

        result = await client.generate_with_flash_async(prompt='Test prompt', system_instruction=None)

        assert result == 'Generated content'
        # Should use cached model, not create new one
        mock_model.generate_content_async.assert_called_once()

    @patch('app.lib.services.gemini.genai')
    def test_generate_with_pro_uses_cached_model_without_system_instruction(self, mock_genai):
        """Test Pro model uses cached model when no system instruction provided."""
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = 'Generated content'
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        mock_genai.configure = Mock()

        client = GeminiClient(api_key='test-key')
        client.pro_model = mock_model

        result = client.generate_with_pro(prompt='Test prompt', system_instruction=None)

        assert result == 'Generated content'
        # Should use cached model
        mock_model.generate_content.assert_called_once()

    @patch('app.lib.services.gemini.genai')
    def test_generate_with_pro_creates_new_model_with_system_instruction(self, mock_genai):
        """Test Pro model creates new model instance when system instruction provided."""
        mock_cached_model = Mock()
        mock_new_model = Mock()
        mock_response = Mock()
        mock_response.text = 'Generated content'
        mock_new_model.generate_content.return_value = mock_response

        mock_genai.GenerativeModel.return_value = mock_new_model
        mock_genai.configure = Mock()

        client = GeminiClient(api_key='test-key')
        client.pro_model = mock_cached_model

        result = client.generate_with_pro(prompt='Test prompt', system_instruction='Custom instruction')

        assert result == 'Generated content'
        # Should create new model with system instruction
        mock_genai.GenerativeModel.assert_called()
        mock_new_model.generate_content.assert_called_once()
        # Cached model should NOT be called
        mock_cached_model.generate_content.assert_not_called()
