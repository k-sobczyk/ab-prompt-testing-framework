"""Variant Tester - runs tests on multiple prompt variants and saves results."""

import asyncio
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import pandas as pd

from app.lib.common.constants import DEFAULT_OUTPUT_DIR, DEFAULT_TEMPERATURE_TESTING, MAX_TESTS, MIN_TESTS
from app.lib.common.errors import InvalidPromptError
from app.lib.services.gemini import GeminiClient


class TestResult:
    """Container for variant test results."""

    def __init__(
        self,
        prompts: dict[str, str],
        test_case: str,
        num_tests: int,
        results: list[dict],
        errors: list[dict] | None = None,
    ):
        """Initialize test result container with prompts, test data, and optional errors."""
        self.prompts = prompts
        self.test_case = test_case
        self.num_tests = num_tests
        self.results = results
        self.errors = errors or []
        self.timestamp = datetime.now()

    def to_dataframe(self) -> pd.DataFrame:
        """Convert results to pandas DataFrame."""
        return pd.DataFrame(self.results)

    def to_csv(self, filepath: str) -> str:
        """Save results to CSV file and return the file path."""
        df = self.to_dataframe()
        df.to_csv(filepath, index=False, encoding='utf-8')
        return filepath


class VariantTester:
    """Testing framework for comparing multiple prompt variants."""

    def __init__(self, client: GeminiClient | None = None):
        """Initialize Variant Tester with optional GeminiClient (creates new one if not provided)."""
        self.client = client or GeminiClient()

    def _validate_inputs(self, prompts: dict[str, str], test_case: str, num_tests: int) -> None:
        """Validate test inputs."""
        if not prompts:
            raise InvalidPromptError('Must provide at least one prompt variant')

        for variant_name, prompt_text in prompts.items():
            if not prompt_text.strip():
                raise InvalidPromptError(f'Prompt for variant "{variant_name}" cannot be empty')

        if not test_case.strip():
            raise InvalidPromptError('Test case cannot be empty')

        if num_tests < MIN_TESTS or num_tests > MAX_TESTS:
            raise ValueError(f'Number of tests must be between {MIN_TESTS} and {MAX_TESTS}')

    def _build_result_dict(
        self, test_num: int, variant_name: str, prompt: str, test_case: str, response: str
    ) -> dict:
        """Build result dictionary for a single test."""
        return {
            'test_number': test_num,
            'prompt_version': variant_name,
            'prompt': prompt,
            'test_case': test_case,
            'response': response,
            'response_length': len(response),
            'timestamp': datetime.now().isoformat(),
        }

    def _build_error_dict(self, test_num: int, variant_name: str, error: str) -> dict:
        """Build error dictionary for a failed test."""
        return {'test_number': test_num, 'prompt_version': variant_name, 'error': error}

    async def run_single_test_async(
        self, prompt: str, test_case: str, temperature: float = DEFAULT_TEMPERATURE_TESTING
    ) -> tuple[str, str | None]:
        """Run single test asynchronously and return (response, error) tuple."""
        try:
            response = await self.client.generate_with_flash_async(
                prompt=test_case, system_instruction=prompt, temperature=temperature
            )
            return response, None
        except Exception as e:
            return '', str(e)

    async def run_tests_async(
        self,
        prompts: dict[str, str],
        test_case: str,
        num_tests: int = 10,
        temperature: float = DEFAULT_TEMPERATURE_TESTING,
        progress_callback: Callable[[int, int], None] | None = None,
    ) -> TestResult:
        """Run tests comparing multiple prompt variants with parallel execution (async)."""
        self._validate_inputs(prompts, test_case, num_tests)

        results = []
        errors = []
        num_variants = len(prompts)
        total_iterations = num_tests * num_variants

        for i in range(num_tests):
            test_num = i + 1

            if progress_callback:
                progress_callback(i * num_variants + 1, total_iterations)

            # Create tasks for all variants
            tasks = [
                self.run_single_test_async(prompt=prompt_text, test_case=test_case, temperature=temperature)
                for prompt_text in prompts.values()
            ]

            # Run all variants in parallel
            responses = await asyncio.gather(*tasks)

            # Process results for each variant
            for idx, (variant_name, prompt_text) in enumerate(prompts.items()):
                response, error = responses[idx]

                if progress_callback:
                    progress_callback(i * num_variants + idx + 1, total_iterations)

                if error is None:
                    results.append(self._build_result_dict(test_num, variant_name, prompt_text, test_case, response))
                else:
                    errors.append(self._build_error_dict(test_num, variant_name, error))

        return TestResult(
            prompts=prompts,
            test_case=test_case,
            num_tests=num_tests,
            results=results,
            errors=errors,
        )

    def run_tests_parallel(
        self,
        prompts: dict[str, str],
        test_case: str,
        num_tests: int = 10,
        temperature: float = DEFAULT_TEMPERATURE_TESTING,
        progress_callback: Callable[[int, int], None] | None = None,
    ) -> TestResult:
        """Run tests with parallel execution (sync wrapper for async method)."""
        return asyncio.run(
            self.run_tests_async(prompts, test_case, num_tests, temperature, progress_callback)
        )

    def save_results(
        self, result: TestResult, filename: str | None = None, output_dir: str = DEFAULT_OUTPUT_DIR
    ) -> str:
        """Save test results to CSV (auto-generates filename if not provided)."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        if not filename:
            timestamp = result.timestamp.strftime('%Y%m%d_%H%M%S')
            filename = f'variant_test_results_{timestamp}.csv'

        file_path = output_path / filename

        result.to_csv(str(file_path))

        if result.errors:
            error_filename = filename.replace('.csv', '_errors.csv')
            error_file_path = output_path / error_filename
            errors_df = pd.DataFrame(result.errors)
            errors_df.to_csv(str(error_file_path), index=False, encoding='utf-8')

        return str(file_path)

    async def run_and_save(
        self,
        prompts: dict[str, str],
        test_case: str,
        num_tests: int = 10,
        temperature: float = DEFAULT_TEMPERATURE_TESTING,
        filename: str | None = None,
        output_dir: str = DEFAULT_OUTPUT_DIR,
        progress_callback: Callable[[int, int], None] | None = None,
    ) -> tuple[TestResult, str]:
        """Run tests and save results in one operation (async)."""
        result = await self.run_tests_async(
            prompts=prompts,
            test_case=test_case,
            num_tests=num_tests,
            temperature=temperature,
            progress_callback=progress_callback,
        )

        csv_path = self.save_results(result=result, filename=filename, output_dir=output_dir)

        return result, csv_path
