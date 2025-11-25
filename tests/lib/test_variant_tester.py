"""Unit tests for variant testing module."""

from datetime import datetime
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

import pandas as pd
import pytest

from app.lib.common.constants import MAX_TESTS, MIN_TESTS
from app.lib.common.errors import InvalidPromptError
from app.lib.variant_tester import TestResult, VariantTester


class TestTestResult:
    """Test suite for TestResult container."""

    def test_init_without_errors(self):
        """Test TestResult initialization without errors."""
        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}
        results = [
            {'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'},
            {'test_number': 1, 'prompt_version': 'variant_2', 'response': 'Response 2'},
        ]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

        assert result.prompts == prompts
        assert result.test_case == 'Test case'
        assert result.num_tests == 1
        assert len(result.results) == 2
        assert len(result.errors) == 0
        assert isinstance(result.timestamp, datetime)

    def test_init_with_errors(self):
        """Test TestResult initialization with errors."""
        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}
        results = [{'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'}]
        errors = [{'test_number': 1, 'prompt_version': 'variant_2', 'error': 'API Error'}]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results, errors=errors)

        assert len(result.results) == 1
        assert len(result.errors) == 1
        assert result.errors[0]['error'] == 'API Error'

    def test_to_dataframe(self):
        """Test conversion to pandas DataFrame."""
        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}
        results = [
            {'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'},
            {'test_number': 1, 'prompt_version': 'variant_2', 'response': 'Response 2'},
        ]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

        df = result.to_dataframe()

        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert 'test_number' in df.columns
        assert 'prompt_version' in df.columns
        assert 'response' in df.columns

    def test_to_csv(self, tmp_path):
        """Test saving results to CSV file."""
        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}
        results = [
            {'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'},
            {'test_number': 1, 'prompt_version': 'variant_2', 'response': 'Response 2'},
        ]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

        filepath = tmp_path / 'test_results.csv'
        returned_path = result.to_csv(str(filepath))

        assert returned_path == str(filepath)
        assert filepath.exists()

        # Verify CSV content
        df = pd.read_csv(filepath)
        assert len(df) == 2
        assert 'response' in df.columns


class TestVariantTester:
    """Test suite for VariantTester class."""

    def test_init_without_client(self):
        """Test VariantTester initialization without explicit client."""
        with patch('app.lib.variant_tester.GeminiClient') as mock_client:
            _ = VariantTester()
            mock_client.assert_called_once()

    def test_init_with_client(self):
        """Test VariantTester initialization with explicit client."""
        mock_client = Mock()
        tester = VariantTester(client=mock_client)
        assert tester.client == mock_client

    def test_validate_inputs_empty_prompts(self):
        """Test validation fails for empty prompts dictionary."""
        tester = VariantTester(client=Mock())

        with pytest.raises(InvalidPromptError, match='at least one prompt'):
            tester._validate_inputs({}, 'Test case', 10)

    def test_validate_inputs_empty_prompt_text(self):
        """Test validation fails for empty prompt text."""
        tester = VariantTester(client=Mock())

        with pytest.raises(InvalidPromptError, match='cannot be empty'):
            tester._validate_inputs({'variant_1': '', 'variant_2': 'Prompt 2'}, 'Test case', 10)

    def test_validate_inputs_empty_test_case(self):
        """Test validation fails for empty test case."""
        tester = VariantTester(client=Mock())

        with pytest.raises(InvalidPromptError, match='cannot be empty'):
            tester._validate_inputs({'variant_1': 'Prompt 1'}, '', 10)

    def test_validate_inputs_too_few_tests(self):
        """Test validation fails for too few tests."""
        tester = VariantTester(client=Mock())

        with pytest.raises(ValueError, match='must be between'):
            tester._validate_inputs({'variant_1': 'Prompt 1'}, 'Test case', MIN_TESTS - 1)

    def test_validate_inputs_too_many_tests(self):
        """Test validation fails for too many tests."""
        tester = VariantTester(client=Mock())

        with pytest.raises(ValueError, match='must be between'):
            tester._validate_inputs({'variant_1': 'Prompt 1'}, 'Test case', MAX_TESTS + 1)

    def test_validate_inputs_valid(self):
        """Test validation passes for valid inputs."""
        tester = VariantTester(client=Mock())
        # Should not raise
        tester._validate_inputs({'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}, 'Test case', 10)

    def test_build_result_dict(self):
        """Test building result dictionary."""
        tester = VariantTester(client=Mock())

        result_dict = tester._build_result_dict(
            test_num=1,
            variant_name='variant_1',
            prompt='Test prompt',
            test_case='Test case',
            response='Test response',
        )

        assert result_dict['test_number'] == 1
        assert result_dict['prompt_version'] == 'variant_1'
        assert result_dict['prompt'] == 'Test prompt'
        assert result_dict['test_case'] == 'Test case'
        assert result_dict['response'] == 'Test response'
        assert result_dict['response_length'] == len('Test response')
        assert 'timestamp' in result_dict

    def test_build_error_dict(self):
        """Test building error dictionary."""
        tester = VariantTester(client=Mock())

        error_dict = tester._build_error_dict(test_num=2, variant_name='variant_2', error='API timeout')

        assert error_dict['test_number'] == 2
        assert error_dict['prompt_version'] == 'variant_2'
        assert error_dict['error'] == 'API timeout'

    @pytest.mark.asyncio
    async def test_run_single_test_async_success(self):
        """Test successful single test execution."""
        mock_client = Mock()
        mock_client.generate_with_flash_async = AsyncMock(return_value='Generated response')

        tester = VariantTester(client=mock_client)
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

        tester = VariantTester(client=mock_client)
        response, error = await tester.run_single_test_async(prompt='Test prompt', test_case='Test case')

        assert response == ''
        assert error == 'API Error'

    @pytest.mark.asyncio
    async def test_run_tests_async_success(self):
        """Test successful variant test execution."""
        mock_client = Mock()
        mock_client.generate_with_flash_async = AsyncMock(
            side_effect=['Response V1-1', 'Response V2-1', 'Response V1-2', 'Response V2-2']
        )

        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}

        tester = VariantTester(client=mock_client)
        result = await tester.run_tests_async(prompts=prompts, test_case='Test case', num_tests=2, temperature=0.7)

        assert isinstance(result, TestResult)
        assert result.num_tests == 2
        assert len(result.results) == 4  # 2 tests × 2 variants
        assert len(result.errors) == 0
        assert result.prompts == prompts

    @pytest.mark.asyncio
    async def test_run_tests_async_three_variants(self):
        """Test with 3 variants."""
        mock_client = Mock()
        mock_client.generate_with_flash_async = AsyncMock(return_value='Response')

        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2', 'variant_3': 'Prompt 3'}

        tester = VariantTester(client=mock_client)
        result = await tester.run_tests_async(prompts=prompts, test_case='Test case', num_tests=2)

        assert len(result.results) == 6  # 2 tests × 3 variants
        assert len(result.errors) == 0

    @pytest.mark.asyncio
    async def test_run_tests_async_with_failures(self):
        """Test variant tests handle partial failures."""
        mock_client = Mock()

        async def mock_generate(prompt, system_instruction, temperature):
            if '1' in system_instruction:
                return 'Response V1'
            else:
                raise Exception('API Error V2')

        mock_client.generate_with_flash_async = AsyncMock(side_effect=mock_generate)

        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}

        tester = VariantTester(client=mock_client)
        result = await tester.run_tests_async(prompts=prompts, test_case='Test case', num_tests=1)

        assert len(result.results) == 1  # Only variant_1 succeeded
        assert len(result.errors) == 1  # variant_2 failed
        assert result.errors[0]['prompt_version'] == 'variant_2'

    @pytest.mark.asyncio
    async def test_run_tests_async_with_progress_callback(self):
        """Test variant tests call progress callback."""
        mock_client = Mock()
        mock_client.generate_with_flash_async = AsyncMock(return_value='Response')

        progress_calls = []

        def progress_callback(current, total):
            progress_calls.append((current, total))

        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}

        tester = VariantTester(client=mock_client)
        await tester.run_tests_async(
            prompts=prompts, test_case='Test case', num_tests=2, progress_callback=progress_callback
        )

        # Should be called for each variant (2 tests × 2 variants = 4 calls)
        assert len(progress_calls) >= 2
        assert progress_calls[-1][1] == 4  # Total should be 4

    @pytest.mark.asyncio
    async def test_run_tests_async_validation_error(self):
        """Test variant tests validate inputs before execution."""
        mock_client = Mock()
        tester = VariantTester(client=mock_client)

        with pytest.raises(InvalidPromptError):
            await tester.run_tests_async(prompts={}, test_case='Test case', num_tests=5)

    def test_run_tests_parallel_wrapper(self):
        """Test synchronous wrapper for async method."""
        mock_client = Mock()
        mock_client.generate_with_flash_async = AsyncMock(return_value='Response')

        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}

        tester = VariantTester(client=mock_client)
        result = tester.run_tests_parallel(prompts=prompts, test_case='Test case', num_tests=1)

        assert isinstance(result, TestResult)
        assert result.num_tests == 1

    def test_save_results_auto_filename(self, tmp_path):
        """Test saving results with auto-generated filename."""
        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}
        results = [
            {'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'},
            {'test_number': 1, 'prompt_version': 'variant_2', 'response': 'Response 2'},
        ]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

        tester = VariantTester(client=Mock())
        saved_path = tester.save_results(result, filename=None, output_dir=str(tmp_path))

        assert Path(saved_path).exists()
        assert Path(saved_path).parent == tmp_path
        assert 'variant_test_results' in Path(saved_path).name

    def test_save_results_custom_filename(self, tmp_path):
        """Test saving results with custom filename."""
        prompts = {'variant_1': 'Prompt 1'}
        results = [{'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'}]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

        tester = VariantTester(client=Mock())
        saved_path = tester.save_results(result, filename='custom_results.csv', output_dir=str(tmp_path))

        assert Path(saved_path).name == 'custom_results.csv'
        assert Path(saved_path).exists()

    def test_save_results_with_errors(self, tmp_path):
        """Test saving results with errors creates error file."""
        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}
        results = [{'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'}]
        errors = [{'test_number': 1, 'prompt_version': 'variant_2', 'error': 'API Error'}]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results, errors=errors)

        tester = VariantTester(client=Mock())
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
        prompts = {'variant_1': 'Prompt 1'}
        results = [{'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'}]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

        output_dir = tmp_path / 'new_dir' / 'nested'
        tester = VariantTester(client=Mock())
        saved_path = tester.save_results(result, filename='test.csv', output_dir=str(output_dir))

        assert output_dir.exists()
        assert Path(saved_path).exists()

    @pytest.mark.asyncio
    async def test_run_and_save(self, tmp_path):
        """Test run_and_save executes tests and saves results."""
        mock_client = Mock()
        mock_client.generate_with_flash_async = AsyncMock(return_value='Response')

        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}

        tester = VariantTester(client=mock_client)
        result, csv_path = await tester.run_and_save(
            prompts=prompts, test_case='Test case', num_tests=1, filename='test.csv', output_dir=str(tmp_path)
        )

        assert isinstance(result, TestResult)
        assert Path(csv_path).exists()
        assert result.num_tests == 1
