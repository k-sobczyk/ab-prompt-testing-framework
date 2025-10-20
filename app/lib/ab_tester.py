"""
A/B Tester
Runs A/B tests on two prompt versions and saves results.
"""

import csv
from pathlib import Path
from typing import Optional, Callable
from datetime import datetime
import pandas as pd

from .gemini_client import GeminiClient


class ABTestResult:
    """Container for A/B test results."""

    def __init__(
        self,
        prompt_a: str,
        prompt_b: str,
        test_case: str,
        num_tests: int,
        results: list[dict]
    ):
        """
        Initialize test result.

        Args:
            prompt_a: First prompt version
            prompt_b: Second prompt version
            test_case: Test case/question
            num_tests: Number of tests run
            results: List of result dictionaries
        """
        self.prompt_a = prompt_a
        self.prompt_b = prompt_b
        self.test_case = test_case
        self.num_tests = num_tests
        self.results = results
        self.timestamp = datetime.now()

    def to_dataframe(self) -> pd.DataFrame:
        """Convert results to pandas DataFrame."""
        return pd.DataFrame(self.results)

    def to_csv(self, filepath: str) -> str:
        """
        Save results to CSV file.

        Args:
            filepath: Path to save CSV

        Returns:
            Path to saved file
        """
        df = self.to_dataframe()
        df.to_csv(filepath, index=False, encoding="utf-8")
        return filepath


class ABTester:
    """A/B testing framework for prompt comparison."""

    def __init__(self, client: Optional[GeminiClient] = None):
        """
        Initialize A/B Tester.

        Args:
            client: GeminiClient instance. Creates new one if not provided.
        """
        self.client = client or GeminiClient()

    def run_single_test(
        self,
        prompt: str,
        test_case: str,
        temperature: float = 0.7
    ) -> str:
        """
        Run a single test with given prompt.

        Args:
            prompt: System prompt to test
            test_case: Test case/user question
            temperature: Sampling temperature

        Returns:
            Model response
        """
        try:
            response = self.client.generate_with_flash(
                prompt=test_case,
                system_instruction=prompt,
                temperature=temperature
            )
            return response
        except Exception as e:
            return f"ERROR: {str(e)}"

    def run_ab_tests(
        self,
        prompt_a: str,
        prompt_b: str,
        test_case: str,
        num_tests: int = 10,
        temperature: float = 0.7,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> ABTestResult:
        """
        Run A/B tests comparing two prompts.

        Args:
            prompt_a: First prompt version
            prompt_b: Second prompt version
            test_case: Test case/user question
            num_tests: Number of test iterations
            temperature: Sampling temperature
            progress_callback: Optional callback(current, total) for progress

        Returns:
            ABTestResult with all test data
        """
        if not prompt_a.strip() or not prompt_b.strip():
            raise ValueError("Prompts cannot be empty")
        if not test_case.strip():
            raise ValueError("Test case cannot be empty")
        if num_tests < 1 or num_tests > 50:
            raise ValueError("Number of tests must be between 1 and 50")

        results = []
        total_iterations = num_tests * 2  # A and B for each test

        for i in range(num_tests):
            test_num = i + 1

            # Test Prompt A
            if progress_callback:
                progress_callback(i * 2 + 1, total_iterations)

            response_a = self.run_single_test(
                prompt=prompt_a,
                test_case=test_case,
                temperature=temperature
            )

            # Test Prompt B
            if progress_callback:
                progress_callback(i * 2 + 2, total_iterations)

            response_b = self.run_single_test(
                prompt=prompt_b,
                test_case=test_case,
                temperature=temperature
            )

            # Store results
            results.append({
                "test_number": test_num,
                "prompt_version": "A",
                "prompt": prompt_a,
                "test_case": test_case,
                "response": response_a,
                "response_length": len(response_a),
                "timestamp": datetime.now().isoformat()
            })

            results.append({
                "test_number": test_num,
                "prompt_version": "B",
                "prompt": prompt_b,
                "test_case": test_case,
                "response": response_b,
                "response_length": len(response_b),
                "timestamp": datetime.now().isoformat()
            })

        return ABTestResult(
            prompt_a=prompt_a,
            prompt_b=prompt_b,
            test_case=test_case,
            num_tests=num_tests,
            results=results
        )

    def save_results(
        self,
        result: ABTestResult,
        filename: Optional[str] = None,
        output_dir: str = "data"
    ) -> str:
        """
        Save A/B test results to CSV.

        Args:
            result: ABTestResult instance
            filename: Custom filename (auto-generated if None)
            output_dir: Output directory

        Returns:
            Path to saved CSV file
        """
        # Create output directory if doesn't exist
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Generate filename if not provided
        if not filename:
            timestamp = result.timestamp.strftime("%Y%m%d_%H%M%S")
            filename = f"ab_test_results_{timestamp}.csv"

        # Full file path
        file_path = output_path / filename

        # Save to CSV
        result.to_csv(str(file_path))

        return str(file_path)

    def run_and_save(
        self,
        prompt_a: str,
        prompt_b: str,
        test_case: str,
        num_tests: int = 10,
        temperature: float = 0.7,
        filename: Optional[str] = None,
        output_dir: str = "data",
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> tuple[ABTestResult, str]:
        """
        Run A/B tests and save results in one operation.

        Args:
            prompt_a: First prompt version
            prompt_b: Second prompt version
            test_case: Test case/user question
            num_tests: Number of test iterations
            temperature: Sampling temperature
            filename: Custom filename (auto-generated if None)
            output_dir: Output directory
            progress_callback: Optional callback(current, total) for progress

        Returns:
            Tuple of (ABTestResult, csv_file_path)
        """
        # Run tests
        result = self.run_ab_tests(
            prompt_a=prompt_a,
            prompt_b=prompt_b,
            test_case=test_case,
            num_tests=num_tests,
            temperature=temperature,
            progress_callback=progress_callback
        )

        # Save results
        csv_path = self.save_results(
            result=result,
            filename=filename,
            output_dir=output_dir
        )

        return result, csv_path
