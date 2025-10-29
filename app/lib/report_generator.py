"""Report Generator - analyzes A/B test results using Gemini Pro."""

from datetime import datetime
from pathlib import Path

from app.lib.ab_tester import ABTestResult
from app.lib.common.constants import DEFAULT_REPORT_DIR, DEFAULT_TEMPERATURE_REPORT
from app.lib.prompts.ab_analysis_prompt import AB_ANALYSIS_PROMPT, ab_analysis_user_prompt, ab_report_metadata
from app.lib.services.gemini import GeminiClient


class ReportGenerator:
    """Generates analysis reports for A/B test results using Gemini Pro."""

    def __init__(self, client: GeminiClient | None = None):
        """Initialize Report Generator with optional GeminiClient."""
        self.client = client or GeminiClient()
        self.default_analysis_prompt = AB_ANALYSIS_PROMPT

    def _prepare_analysis_prompt(self, result: ABTestResult, custom_instructions: str | None = None) -> str:
        """Prepare prompt for Gemini Pro analysis with test data and instructions."""
        # Convert results to CSV string
        df = result.to_dataframe()
        csv_data = df.to_csv(index=False)

        # Build analysis prompt using helper function
        base_instructions = custom_instructions or self.default_analysis_prompt

        analysis_prompt = ab_analysis_user_prompt(
            prompt_a=result.prompt_a,
            prompt_b=result.prompt_b,
            test_case=result.test_case,
            num_tests=result.num_tests,
            csv_data=csv_data,
            base_instructions=base_instructions,
        )

        return analysis_prompt

    def generate_report(
        self,
        result: ABTestResult,
        custom_instructions: str | None = None,
        temperature: float = DEFAULT_TEMPERATURE_REPORT,
    ) -> str:
        """Generate analysis report using Gemini Pro (reasoning model)."""
        if not result.results:
            raise ValueError('No test results to analyze')

        # Prepare analysis prompt
        analysis_prompt = self._prepare_analysis_prompt(result=result, custom_instructions=custom_instructions)

        # Generate report using Gemini Pro (reasoning model)
        try:
            report = self.client.generate_with_pro(prompt=analysis_prompt, temperature=temperature)

            # Add metadata header using helper function
            metadata = ab_report_metadata(
                test_case=result.test_case,
                num_tests=result.num_tests,
                timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            )
            return metadata + report

        except Exception as e:
            raise Exception(f'Failed to generate report: {str(e)}') from e

    def save_report(self, report: str, filename: str | None = None, output_dir: str = DEFAULT_REPORT_DIR) -> str:
        """Save report to markdown file (auto-generates filename if not provided)."""
        # Create output directory if doesn't exist
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Generate filename if not provided
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'ab_analysis_report_{timestamp}.md'

        # Ensure .md extension
        if not filename.endswith('.md'):
            filename += '.md'

        # Full file path
        file_path = output_path / filename

        # Save report
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(report)

        return str(file_path)

    def generate_and_save(
        self,
        result: ABTestResult,
        custom_instructions: str | None = None,
        filename: str | None = None,
        output_dir: str = DEFAULT_REPORT_DIR,
        temperature: float = DEFAULT_TEMPERATURE_REPORT,
    ) -> tuple[str, str]:
        """Generate and save analysis report in one operation."""
        # Generate report
        report = self.generate_report(result=result, custom_instructions=custom_instructions, temperature=temperature)

        # Save to file
        file_path = self.save_report(report=report, filename=filename, output_dir=output_dir)

        return report, file_path

    def generate_summary(self, result: ABTestResult) -> dict:
        """Generate quick statistical summary without full report."""
        import math

        df = result.to_dataframe()

        # Separate A and B results
        df_a = df[df['prompt_version'] == 'A']
        df_b = df[df['prompt_version'] == 'B']

        # Calculate means
        mean_a = float(df_a['response_length'].mean())
        mean_b = float(df_b['response_length'].mean())

        # Calculate percentage difference (safe from division by zero and NaN)
        if not math.isnan(mean_a) and not math.isnan(mean_b) and mean_a > 0:
            length_diff_pct = ((mean_b - mean_a) / mean_a) * 100
        else:
            length_diff_pct = None  # Cannot calculate percentage without valid baseline

        summary = {
            'total_tests': result.num_tests,
            'prompt_a': {
                'avg_length': mean_a,
                'min_length': df_a['response_length'].min(),
                'max_length': df_a['response_length'].max(),
            },
            'prompt_b': {
                'avg_length': mean_b,
                'min_length': df_b['response_length'].min(),
                'max_length': df_b['response_length'].max(),
            },
            'length_difference_pct': length_diff_pct,
        }

        return summary
