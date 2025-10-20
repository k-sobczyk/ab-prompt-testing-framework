"""
Report Generator
Analyzes A/B test results using Gemini Pro and generates reports.
"""

from pathlib import Path
from typing import Optional
from datetime import datetime
import pandas as pd

from .gemini_client import GeminiClient
from .ab_tester import ABTestResult


class ReportGenerator:
    """Generates analysis reports for A/B test results using Gemini Pro."""

    def __init__(self, client: Optional[GeminiClient] = None):
        """
        Initialize Report Generator.

        Args:
            client: GeminiClient instance. Creates new one if not provided.
        """
        self.client = client or GeminiClient()
        self.default_analysis_prompt = self._load_default_prompt()

    def _load_default_prompt(self) -> str:
        """Load default analysis prompt from file."""
        prompt_path = Path(__file__).parent.parent / "prompts" / "ab_analysis_prompt.txt"
        try:
            with open(prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            # Fallback if file doesn't exist
            return """Jesteś ekspertem w prompt engineering i ewaluacji LLM.
Przeanalizuj wyniki testów A/B i dostarcz szczegółową analizę z rekomendacjami."""

    def _prepare_analysis_prompt(
        self,
        result: ABTestResult,
        custom_instructions: Optional[str] = None
    ) -> str:
        """
        Prepare prompt for Gemini Pro analysis.

        Args:
            result: ABTestResult with test data
            custom_instructions: Optional custom analysis instructions

        Returns:
            Formatted prompt for analysis
        """
        # Convert results to CSV string
        df = result.to_dataframe()
        csv_data = df.to_csv(index=False)

        # Build analysis prompt
        base_instructions = custom_instructions or self.default_analysis_prompt

        analysis_prompt = f"""{base_instructions}

---
## Dane testowe

**Prompt A:**
```
{result.prompt_a}
```

**Prompt B:**
```
{result.prompt_b}
```

**Test Case:**
```
{result.test_case}
```

**Liczba testów:** {result.num_tests}

**Wyniki (CSV):**
```csv
{csv_data}
```
---

Przygotuj kompleksowy raport analizy w formacie Markdown.
"""
        return analysis_prompt

    def generate_report(
        self,
        result: ABTestResult,
        custom_instructions: Optional[str] = None,
        temperature: float = 0.5
    ) -> str:
        """
        Generate analysis report using Gemini Pro.

        Args:
            result: ABTestResult with test data
            custom_instructions: Optional custom analysis instructions
            temperature: Sampling temperature (lower = more focused)

        Returns:
            Generated markdown report
        """
        if not result.results:
            raise ValueError("No test results to analyze")

        # Prepare analysis prompt
        analysis_prompt = self._prepare_analysis_prompt(
            result=result,
            custom_instructions=custom_instructions
        )

        # Generate report using Gemini Pro (reasoning model)
        try:
            report = self.client.generate_with_pro(
                prompt=analysis_prompt,
                temperature=temperature
            )

            # Add metadata header
            metadata = f"""# A/B Test Analysis Report

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Test Case:** {result.test_case}
**Number of Tests:** {result.num_tests}

---

"""
            return metadata + report

        except Exception as e:
            raise Exception(f"Failed to generate report: {str(e)}")

    def save_report(
        self,
        report: str,
        filename: Optional[str] = None,
        output_dir: str = "reports"
    ) -> str:
        """
        Save report to markdown file.

        Args:
            report: Generated report text
            filename: Custom filename (auto-generated if None)
            output_dir: Output directory

        Returns:
            Path to saved report file
        """
        # Create output directory if doesn't exist
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Generate filename if not provided
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ab_analysis_report_{timestamp}.md"

        # Ensure .md extension
        if not filename.endswith(".md"):
            filename += ".md"

        # Full file path
        file_path = output_path / filename

        # Save report
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(report)

        return str(file_path)

    def generate_and_save(
        self,
        result: ABTestResult,
        custom_instructions: Optional[str] = None,
        filename: Optional[str] = None,
        output_dir: str = "reports",
        temperature: float = 0.5
    ) -> tuple[str, str]:
        """
        Generate and save analysis report in one operation.

        Args:
            result: ABTestResult with test data
            custom_instructions: Optional custom analysis instructions
            filename: Custom filename (auto-generated if None)
            output_dir: Output directory
            temperature: Sampling temperature

        Returns:
            Tuple of (report_text, saved_file_path)
        """
        # Generate report
        report = self.generate_report(
            result=result,
            custom_instructions=custom_instructions,
            temperature=temperature
        )

        # Save to file
        file_path = self.save_report(
            report=report,
            filename=filename,
            output_dir=output_dir
        )

        return report, file_path

    def generate_summary(self, result: ABTestResult) -> dict:
        """
        Generate quick statistical summary without full report.

        Args:
            result: ABTestResult with test data

        Returns:
            Dictionary with summary statistics
        """
        df = result.to_dataframe()

        # Separate A and B results
        df_a = df[df["prompt_version"] == "A"]
        df_b = df[df["prompt_version"] == "B"]

        summary = {
            "total_tests": result.num_tests,
            "prompt_a": {
                "avg_length": df_a["response_length"].mean(),
                "min_length": df_a["response_length"].min(),
                "max_length": df_a["response_length"].max(),
            },
            "prompt_b": {
                "avg_length": df_b["response_length"].mean(),
                "min_length": df_b["response_length"].min(),
                "max_length": df_b["response_length"].max(),
            },
            "length_difference_pct": (
                (df_b["response_length"].mean() - df_a["response_length"].mean())
                / df_a["response_length"].mean()
                * 100
            ),
        }

        return summary
