"""A/B Tester - runs tests on two prompt versions and saves results."""

import asyncio
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import pandas as pd

from app.lib.common.constants import DEFAULT_OUTPUT_DIR, DEFAULT_TEMPERATURE_TESTING, MAX_TESTS, MIN_TESTS
from app.lib.common.errors import InvalidPromptError
from app.lib.services.gemini import GeminiClient


class ABTestResult:
    """Container for A/B test results."""

    def __init__(
        self,
        prompt_a: str,
        prompt_b: str,
        test_case: str,
        num_tests: int,
        results: list[dict],
        errors: list[dict] | None = None,
    ):
        """Initialize test result container with prompts, test data, and optional errors."""
        self.prompt_a = prompt_a
        self.prompt_b = prompt_b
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


class ABTester:
    """A/B testing framework for prompt comparison."""

    def __init__(self, client: GeminiClient | None = None):
        """Initialize A/B Tester with optional GeminiClient (creates new one if not provided)."""
        self.client = client or GeminiClient()

    def _validate_inputs(self, prompt_a: str, prompt_b: str, test_case: str, num_tests: int) -> None:
        """Validate test inputs."""
        if not prompt_a.strip() or not prompt_b.strip():
            raise InvalidPromptError('Prompts cannot be empty')
        if not test_case.strip():
            raise InvalidPromptError('Test case cannot be empty')
        if num_tests < MIN_TESTS or num_tests > MAX_TESTS:
            raise ValueError(f'Number of tests must be between {MIN_TESTS} and {MAX_TESTS}')

    def _build_result_dict(
        self, test_num: int, prompt_version: str, prompt: str, test_case: str, response: str
    ) -> dict:
        """Build result dictionary for a single test."""
        return {
            'test_number': test_num,
            'prompt_version': prompt_version,
            'prompt': prompt,
            'test_case': test_case,
            'response': response,
            'response_length': len(response),
            'timestamp': datetime.now().isoformat(),
        }

    def _build_error_dict(self, test_num: int, prompt_version: str, error: str) -> dict:
        """Build error dictionary for a failed test."""
        return {'test_number': test_num, 'prompt_version': prompt_version, 'error': error}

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

    async def run_ab_tests_async(
        self,
        prompt_a: str,
        prompt_b: str,
        test_case: str,
        num_tests: int = 10,
        temperature: float = DEFAULT_TEMPERATURE_TESTING,
        progress_callback: Callable[[int, int], None] | None = None,
    ) -> ABTestResult:
        """Run A/B tests comparing two prompts with parallel execution (async)."""
        self._validate_inputs(prompt_a, prompt_b, test_case, num_tests)

        results = []
        errors = []
        total_iterations = num_tests * 2

        for i in range(num_tests):
            test_num = i + 1

            if progress_callback:
                progress_callback(i * 2 + 1, total_iterations)

            tasks = [
                self.run_single_test_async(prompt=prompt_a, test_case=test_case, temperature=temperature),
                self.run_single_test_async(prompt=prompt_b, test_case=test_case, temperature=temperature),
            ]

            responses = await asyncio.gather(*tasks)
            response_a, error_a = responses[0]
            response_b, error_b = responses[1]

            if progress_callback:
                progress_callback(i * 2 + 2, total_iterations)

            if error_a is None:
                results.append(self._build_result_dict(test_num, 'A', prompt_a, test_case, response_a))
            else:
                errors.append(self._build_error_dict(test_num, 'A', error_a))

            if error_b is None:
                results.append(self._build_result_dict(test_num, 'B', prompt_b, test_case, response_b))
            else:
                errors.append(self._build_error_dict(test_num, 'B', error_b))

        return ABTestResult(
            prompt_a=prompt_a,
            prompt_b=prompt_b,
            test_case=test_case,
            num_tests=num_tests,
            results=results,
            errors=errors,
        )

    def run_ab_tests_parallel(
        self,
        prompt_a: str,
        prompt_b: str,
        test_case: str,
        num_tests: int = 10,
        temperature: float = DEFAULT_TEMPERATURE_TESTING,
        progress_callback: Callable[[int, int], None] | None = None,
    ) -> ABTestResult:
        """Run A/B tests with parallel execution (sync wrapper for async method)."""
        return asyncio.run(
            self.run_ab_tests_async(prompt_a, prompt_b, test_case, num_tests, temperature, progress_callback)
        )

    def save_results(
        self, result: ABTestResult, filename: str | None = None, output_dir: str = DEFAULT_OUTPUT_DIR
    ) -> str:
        """Save A/B test results to CSV (auto-generates filename if not provided)."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        if not filename:
            timestamp = result.timestamp.strftime('%Y%m%d_%H%M%S')
            filename = f'ab_test_results_{timestamp}.csv'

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
        prompt_a: str,
        prompt_b: str,
        test_case: str,
        num_tests: int = 10,
        temperature: float = DEFAULT_TEMPERATURE_TESTING,
        filename: str | None = None,
        output_dir: str = DEFAULT_OUTPUT_DIR,
        progress_callback: Callable[[int, int], None] | None = None,
    ) -> tuple[ABTestResult, str]:
        """Run A/B tests and save results in one operation (async)."""
        result = await self.run_ab_tests_async(
            prompt_a=prompt_a,
            prompt_b=prompt_b,
            test_case=test_case,
            num_tests=num_tests,
            temperature=temperature,
            progress_callback=progress_callback,
        )

        csv_path = self.save_results(result=result, filename=filename, output_dir=output_dir)

        return result, csv_path
