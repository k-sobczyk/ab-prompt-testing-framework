"""Unit tests for A/B testing module."""

from datetime import datetime
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

import pandas as pd
import pytest

from app.lib.ab_tester import ABTester, ABTestResult
from app.lib.common.constants import MAX_TESTS, MIN_TESTS
from app.lib.common.errors import InvalidPromptError


class TestABTestResult:
    """Test suite for ABTestResult container."""

    def test_init_without_errors(self):
        """Test ABTestResult initialization without errors."""
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'},
            {'test_number': 1, 'prompt_version': 'B', 'response': 'Response B'},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        assert result.prompt_a == 'Prompt A'
        assert result.prompt_b == 'Prompt B'
        assert result.test_case == 'Test case'
        assert result.num_tests == 1
        assert len(result.results) == 2
        assert len(result.errors) == 0
        assert isinstance(result.timestamp, datetime)

    def test_init_with_errors(self):
        """Test ABTestResult initialization with errors."""
        results = [{'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'}]
        errors = [{'test_number': 1, 'prompt_version': 'B', 'error': 'API Error'}]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results, errors=errors
        )

        assert len(result.results) == 1
        assert len(result.errors) == 1
        assert result.errors[0]['error'] == 'API Error'

    def test_to_dataframe(self):
        """Test conversion to pandas DataFrame."""
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'},
            {'test_number': 1, 'prompt_version': 'B', 'response': 'Response B'},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        df = result.to_dataframe()

        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert 'test_number' in df.columns
        assert 'prompt_version' in df.columns
        assert 'response' in df.columns

    def test_to_csv(self, tmp_path):
        """Test saving results to CSV file."""
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'},
            {'test_number': 1, 'prompt_version': 'B', 'response': 'Response B'},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        filepath = tmp_path / 'test_results.csv'
        returned_path = result.to_csv(str(filepath))

        assert returned_path == str(filepath)
        assert filepath.exists()

        # Verify CSV content
        df = pd.read_csv(filepath)
        assert len(df) == 2
        assert 'response' in df.columns


class TestABTester:
    """Test suite for ABTester class."""

    def test_init_without_client(self):
        """Test ABTester initialization without explicit client."""
        with patch('app.lib.ab_tester.GeminiClient') as mock_client:
            _ = ABTester()
            mock_client.assert_called_once()

    def test_init_with_client(self):
        """Test ABTester initialization with explicit client."""
        mock_client = Mock()
        tester = ABTester(client=mock_client)
        assert tester.client == mock_client

    def test_validate_inputs_empty_prompt_a(self):
        """Test validation fails for empty prompt A."""
        tester = ABTester(client=Mock())

        with pytest.raises(InvalidPromptError, match='cannot be empty'):
            tester._validate_inputs('', 'Prompt B', 'Test case', 10)

    def test_validate_inputs_empty_prompt_b(self):
        """Test validation fails for empty prompt B."""
        tester = ABTester(client=Mock())

        with pytest.raises(InvalidPromptError, match='cannot be empty'):
            tester._validate_inputs('Prompt A', '', 'Test case', 10)

    def test_validate_inputs_empty_test_case(self):
        """Test validation fails for empty test case."""
        tester = ABTester(client=Mock())

        with pytest.raises(InvalidPromptError, match='cannot be empty'):
            tester._validate_inputs('Prompt A', 'Prompt B', '', 10)

    def test_validate_inputs_too_few_tests(self):
        """Test validation fails for too few tests."""
        tester = ABTester(client=Mock())

        with pytest.raises(ValueError, match='must be between'):
            tester._validate_inputs('Prompt A', 'Prompt B', 'Test case', MIN_TESTS - 1)

    def test_validate_inputs_too_many_tests(self):
        """Test validation fails for too many tests."""
        tester = ABTester(client=Mock())

        with pytest.raises(ValueError, match='must be between'):
            tester._validate_inputs('Prompt A', 'Prompt B', 'Test case', MAX_TESTS + 1)

    def test_validate_inputs_valid(self):
        """Test validation passes for valid inputs."""
        tester = ABTester(client=Mock())
        # Should not raise
        tester._validate_inputs('Prompt A', 'Prompt B', 'Test case', 10)

    def test_build_result_dict(self):
        """Test building result dictionary."""
        tester = ABTester(client=Mock())

        result_dict = tester._build_result_dict(
            test_num=1, prompt_version='A', prompt='Test prompt', test_case='Test case', response='Test response'
        )

        assert result_dict['test_number'] == 1
        assert result_dict['prompt_version'] == 'A'
        assert result_dict['prompt'] == 'Test prompt'
        assert result_dict['test_case'] == 'Test case'
        assert result_dict['response'] == 'Test response'
        assert result_dict['response_length'] == len('Test response')
        assert 'timestamp' in result_dict

    def test_build_error_dict(self):
        """Test building error dictionary."""
        tester = ABTester(client=Mock())

        error_dict = tester._build_error_dict(test_num=2, prompt_version='B', error='API timeout')

        assert error_dict['test_number'] == 2
        assert error_dict['prompt_version'] == 'B'
        assert error_dict['error'] == 'API timeout'

    @pytest.mark.asyncio
    async def test_run_single_test_async_success(self):
        """Test successful single test execution."""
        mock_client = Mock()
        mock_client.generate_with_flash_async = AsyncMock(return_value='Generated response')

        tester = ABTester(client=mock_client)
        response, error = await tester.run_single_test_async(
            prompt='Test prompt', test_case='Test case', temperature=0.7
        )

        assert response == 'Generated response'
        assert error is None
        mock_client.generate_with_flash_async.assert_called_once_with(
            prompt='Test case', system_instruction='Test prompt', temperature=0.7
        )

    @pytest.mark.asyncio
    async def test_run_single_test_async_failure(self):
        """Test single test handles API errors."""
        mock_client = Mock()
        mock_client.generate_with_flash_async = AsyncMock(side_effect=Exception('API Error'))

        tester = ABTester(client=mock_client)
        response, error = await tester.run_single_test_async(prompt='Test prompt', test_case='Test case')

        assert response == ''
        assert error == 'API Error'

    @pytest.mark.asyncio
    async def test_run_ab_tests_async_success(self):
        """Test successful A/B test execution."""
        mock_client = Mock()
        mock_client.generate_with_flash_async = AsyncMock(
            side_effect=['Response A1', 'Response B1', 'Response A2', 'Response B2']
        )

        tester = ABTester(client=mock_client)
        result = await tester.run_ab_tests_async(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=2, temperature=0.7
        )

        assert isinstance(result, ABTestResult)
        assert result.num_tests == 2
        assert len(result.results) == 4  # 2 tests × 2 prompts
        assert len(result.errors) == 0
        assert result.prompt_a == 'Prompt A'
        assert result.prompt_b == 'Prompt B'

    @pytest.mark.asyncio
    async def test_run_ab_tests_async_with_failures(self):
        """Test A/B tests handle partial failures."""
        mock_client = Mock()

        async def mock_generate(prompt, system_instruction, temperature):
            if 'A' in system_instruction:
                return 'Response A'
            else:
                raise Exception('API Error B')

        mock_client.generate_with_flash_async = AsyncMock(side_effect=mock_generate)

        tester = ABTester(client=mock_client)
        result = await tester.run_ab_tests_async(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1
        )

        assert len(result.results) == 1  # Only A succeeded
        assert len(result.errors) == 1  # B failed
        assert result.errors[0]['prompt_version'] == 'B'

    @pytest.mark.asyncio
    async def test_run_ab_tests_async_with_progress_callback(self):
        """Test A/B tests call progress callback."""
        mock_client = Mock()
        mock_client.generate_with_flash_async = AsyncMock(return_value='Response')

        progress_calls = []

        def progress_callback(current, total):
            progress_calls.append((current, total))

        tester = ABTester(client=mock_client)
        await tester.run_ab_tests_async(
            prompt_a='Prompt A',
            prompt_b='Prompt B',
            test_case='Test case',
            num_tests=2,
            progress_callback=progress_callback,
        )

        # Should be called 4 times (2 tests × 2 calls per test)
        assert len(progress_calls) == 4
        assert progress_calls[-1] == (4, 4)  # Final call should be (total, total)

    @pytest.mark.asyncio
    async def test_run_ab_tests_async_validation_error(self):
        """Test A/B tests validate inputs before execution."""
        mock_client = Mock()
        tester = ABTester(client=mock_client)

        with pytest.raises(InvalidPromptError):
            await tester.run_ab_tests_async(prompt_a='', prompt_b='Prompt B', test_case='Test case', num_tests=5)

    def test_run_ab_tests_parallel_wrapper(self):
        """Test synchronous wrapper for async method."""
        mock_client = Mock()
        mock_client.generate_with_flash_async = AsyncMock(return_value='Response')

        tester = ABTester(client=mock_client)
        result = tester.run_ab_tests_parallel(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1
        )

        assert isinstance(result, ABTestResult)
        assert result.num_tests == 1

    def test_save_results_auto_filename(self, tmp_path):
        """Test saving results with auto-generated filename."""
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'},
            {'test_number': 1, 'prompt_version': 'B', 'response': 'Response B'},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        tester = ABTester(client=Mock())
        saved_path = tester.save_results(result, filename=None, output_dir=str(tmp_path))

        assert Path(saved_path).exists()
        assert Path(saved_path).parent == tmp_path
        assert 'ab_test_results' in Path(saved_path).name

    def test_save_results_custom_filename(self, tmp_path):
        """Test saving results with custom filename."""
        results = [{'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'}]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        tester = ABTester(client=Mock())
        saved_path = tester.save_results(result, filename='custom_results.csv', output_dir=str(tmp_path))

        assert Path(saved_path).name == 'custom_results.csv'
        assert Path(saved_path).exists()

    def test_save_results_with_errors(self, tmp_path):
        """Test saving results with errors creates error file."""
        results = [{'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'}]
        errors = [{'test_number': 1, 'prompt_version': 'B', 'error': 'API Error'}]

        result = ABTestResult(
            prompt_a='Prompt A',
            prompt_b='Prompt B',
            test_case='Test case',
            num_tests=1,
            results=results,
            errors=errors,
        )

        tester = ABTester(client=Mock())
        saved_path = tester.save_results(result, filename='test_results.csv', output_dir=str(tmp_path))

        # Check main file exists
        assert Path(saved_path).exists()

        # Check error file exists
        error_path = Path(saved_path).parent / 'test_results_errors.csv'
        assert error_path.exists()

        # Verify error CSV content
        error_df = pd.read_csv(error_path)
        assert len(error_df) == 1
        assert 'error' in error_df.columns

    def test_save_results_creates_directory(self, tmp_path):
        """Test save_results creates output directory if it doesn't exist."""
        results = [{'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'}]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        output_dir = tmp_path / 'new_dir' / 'nested'
        tester = ABTester(client=Mock())
        saved_path = tester.save_results(result, filename='test.csv', output_dir=str(output_dir))

        assert output_dir.exists()
        assert Path(saved_path).exists()

    @pytest.mark.asyncio
    async def test_run_and_save(self, tmp_path):
        """Test run_and_save executes tests and saves results."""
        mock_client = Mock()
        mock_client.generate_with_flash_async = AsyncMock(return_value='Response')

        tester = ABTester(client=mock_client)
        result, csv_path = await tester.run_and_save(
            prompt_a='Prompt A',
            prompt_b='Prompt B',
            test_case='Test case',
            num_tests=1,
            filename='test.csv',
            output_dir=str(tmp_path),
        )

        assert isinstance(result, ABTestResult)
        assert Path(csv_path).exists()
        assert result.num_tests == 1
