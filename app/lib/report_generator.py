"""Report Generator - analyzes variant test results using Gemini Pro."""

from datetime import datetime
from pathlib import Path

from app.lib.common.constants import DEFAULT_REPORT_DIR, DEFAULT_TEMPERATURE_REPORT
from app.lib.prompts.analysis_prompt import ANALYSIS_PROMPT, analysis_user_prompt, report_metadata
from app.lib.services.gemini import GeminiClient
from app.lib.variant_tester import TestResult


class ReportGenerator:
    """Generates analysis reports for variant test results using Gemini Pro."""

    def __init__(self, client: GeminiClient | None = None):
        """Initialize Report Generator with optional GeminiClient."""
        self.client = client or GeminiClient()
        self.default_analysis_prompt = ANALYSIS_PROMPT

    def _prepare_analysis_prompt(self, result: TestResult, custom_instructions: str | None = None) -> str:
        """Prepare prompt for Gemini Pro analysis with test data and instructions."""
        # Convert results to CSV string
        df = result.to_dataframe()
        csv_data = df.to_csv(index=False)

        # Build analysis prompt using helper function
        base_instructions = custom_instructions or self.default_analysis_prompt

        analysis_prompt = analysis_user_prompt(
            prompts=result.prompts,
            test_case=result.test_case,
            num_tests=result.num_tests,
            csv_data=csv_data,
            base_instructions=base_instructions,
        )

        return analysis_prompt

    def generate_report(
        self,
        result: TestResult,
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
            metadata = report_metadata(
                test_case=result.test_case,
                num_tests=result.num_tests,
                timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                num_variants=len(result.prompts),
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
            filename = f'variant_analysis_report_{timestamp}.md'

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
        result: TestResult,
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

    def generate_summary(self, result: TestResult) -> dict:
        """Generate quick statistical summary without full report."""
        # Check if there are any results
        if not result.results:
            raise ValueError('Cannot generate summary: no test results available')

        df = result.to_dataframe()

        # Generate stats for each variant
        variant_stats = {}
        for variant_name in result.prompts.keys():
            df_variant = df[df['prompt_version'] == variant_name]
            if not df_variant.empty:
                variant_stats[variant_name] = {
                    'avg_length': float(df_variant['response_length'].mean()),
                    'min_length': float(df_variant['response_length'].min()),
                    'max_length': float(df_variant['response_length'].max()),
                }
            else:
                variant_stats[variant_name] = {
                    'avg_length': 0.0,
                    'min_length': 0.0,
                    'max_length': 0.0,
                }

        summary = {
            'total_tests': result.num_tests,
            'num_variants': len(result.prompts),
            'variants': variant_stats,
        }

        return summary
