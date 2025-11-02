"""Unit tests for report generation module."""

from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from app.lib.ab_tester import ABTestResult
from app.lib.report_generator import ReportGenerator


class TestReportGenerator:
    """Test suite for ReportGenerator class."""

    def test_init_without_client(self):
        """Test ReportGenerator initialization without explicit client."""
        with patch('app.lib.report_generator.GeminiClient') as mock_client:
            _ = ReportGenerator()
            mock_client.assert_called_once()

    def test_init_with_client(self):
        """Test ReportGenerator initialization with explicit client."""
        mock_client = Mock()
        generator = ReportGenerator(client=mock_client)
        assert generator.client == mock_client

    def test_prepare_analysis_prompt_default(self):
        """Test preparing analysis prompt with default instructions."""
        results = [
            {
                'test_number': 1,
                'prompt_version': 'A',
                'prompt': 'Prompt A',
                'test_case': 'Test case',
                'response': 'Response A',
                'response_length': 10,
                'timestamp': '2025-01-01T00:00:00',
            },
            {
                'test_number': 1,
                'prompt_version': 'B',
                'prompt': 'Prompt B',
                'test_case': 'Test case',
                'response': 'Response B',
                'response_length': 10,
                'timestamp': '2025-01-01T00:00:01',
            },
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        generator = ReportGenerator(client=Mock())
        prompt = generator._prepare_analysis_prompt(result=result, custom_instructions=None)

        assert 'Prompt A' in prompt
        assert 'Prompt B' in prompt
        assert 'Test case' in prompt
        assert 'test_number' in prompt
        assert 'prompt_version' in prompt

    def test_prepare_analysis_prompt_custom_instructions(self):
        """Test preparing analysis prompt with custom instructions."""
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        generator = ReportGenerator(client=Mock())
        custom_instructions = 'Focus on response length and quality'
        prompt = generator._prepare_analysis_prompt(result=result, custom_instructions=custom_instructions)

        assert 'Focus on response length and quality' in prompt

    def test_generate_report_success(self):
        """Test successful report generation."""
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'},
            {'test_number': 1, 'prompt_version': 'B', 'response': 'Response B'},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        mock_client = Mock()
        mock_client.generate_with_pro.return_value = '## Analysis\n\nDetailed analysis here.'

        generator = ReportGenerator(client=mock_client)
        report = generator.generate_report(result=result, temperature=0.5)

        assert '## Analysis' in report
        assert 'Detailed analysis here' in report
        # Should have metadata header
        assert 'Test case' in report or 'test case' in report.lower()
        mock_client.generate_with_pro.assert_called_once()

    def test_generate_report_no_results(self):
        """Test report generation fails when no results."""
        result = ABTestResult(prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=0, results=[])

        generator = ReportGenerator(client=Mock())

        with pytest.raises(ValueError, match='No test results'):
            generator.generate_report(result=result)

    def test_generate_report_api_error(self):
        """Test report generation handles API errors."""
        results = [{'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'}]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        mock_client = Mock()
        mock_client.generate_with_pro.side_effect = Exception('API timeout')

        generator = ReportGenerator(client=mock_client)

        with pytest.raises(Exception, match='Failed to generate report'):
            generator.generate_report(result=result)

    def test_generate_report_custom_temperature(self):
        """Test report generation uses custom temperature."""
        results = [{'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'}]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        mock_client = Mock()
        mock_client.generate_with_pro.return_value = 'Analysis report'

        generator = ReportGenerator(client=mock_client)
        generator.generate_report(result=result, temperature=0.3)

        mock_client.generate_with_pro.assert_called_once()
        call_kwargs = mock_client.generate_with_pro.call_args[1]
        assert call_kwargs['temperature'] == 0.3

    def test_save_report_auto_filename(self, tmp_path):
        """Test saving report with auto-generated filename."""
        generator = ReportGenerator(client=Mock())
        report = '# Test Report\n\nThis is a test report.'

        saved_path = generator.save_report(report=report, filename=None, output_dir=str(tmp_path))

        assert Path(saved_path).exists()
        assert Path(saved_path).parent == tmp_path
        assert 'ab_analysis_report' in Path(saved_path).name
        assert Path(saved_path).suffix == '.md'

        # Verify content
        with open(saved_path, encoding='utf-8') as f:
            content = f.read()
        assert content == report

    def test_save_report_custom_filename(self, tmp_path):
        """Test saving report with custom filename."""
        generator = ReportGenerator(client=Mock())
        report = '# Custom Report'

        saved_path = generator.save_report(report=report, filename='my_report.md', output_dir=str(tmp_path))

        assert Path(saved_path).name == 'my_report.md'
        assert Path(saved_path).exists()

    def test_save_report_auto_add_md_extension(self, tmp_path):
        """Test saving report automatically adds .md extension."""
        generator = ReportGenerator(client=Mock())
        report = '# Report without extension'

        saved_path = generator.save_report(report=report, filename='report_name', output_dir=str(tmp_path))

        assert Path(saved_path).name == 'report_name.md'
        assert Path(saved_path).exists()

    def test_save_report_creates_directory(self, tmp_path):
        """Test save_report creates output directory if it doesn't exist."""
        generator = ReportGenerator(client=Mock())
        report = '# Test Report'

        output_dir = tmp_path / 'new_dir' / 'nested'
        saved_path = generator.save_report(report=report, filename='test.md', output_dir=str(output_dir))

        assert output_dir.exists()
        assert Path(saved_path).exists()

    def test_generate_and_save(self, tmp_path):
        """Test generate_and_save combines generation and saving."""
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'},
            {'test_number': 1, 'prompt_version': 'B', 'response': 'Response B'},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        mock_client = Mock()
        mock_client.generate_with_pro.return_value = '# Analysis Report\n\nDetailed analysis.'

        generator = ReportGenerator(client=mock_client)
        report, file_path = generator.generate_and_save(
            result=result, filename='combined_report.md', output_dir=str(tmp_path), temperature=0.6
        )

        assert '# Analysis Report' in report
        assert Path(file_path).exists()
        assert Path(file_path).name == 'combined_report.md'

        # Verify file content
        with open(file_path, encoding='utf-8') as f:
            content = f.read()
        assert content == report

    def test_generate_summary_basic(self):
        """Test basic summary generation."""
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': 'Short A', 'response_length': 7},
            {'test_number': 2, 'prompt_version': 'A', 'response': 'Medium A', 'response_length': 8},
            {'test_number': 1, 'prompt_version': 'B', 'response': 'Very long B response', 'response_length': 20},
            {'test_number': 2, 'prompt_version': 'B', 'response': 'Another long B', 'response_length': 15},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=2, results=results
        )

        generator = ReportGenerator(client=Mock())
        summary = generator.generate_summary(result=result)

        assert summary['total_tests'] == 2
        assert 'prompt_a' in summary
        assert 'prompt_b' in summary
        assert summary['prompt_a']['avg_length'] == 7.5  # (7 + 8) / 2
        assert summary['prompt_b']['avg_length'] == 17.5  # (20 + 15) / 2
        assert summary['prompt_a']['min_length'] == 7
        assert summary['prompt_a']['max_length'] == 8
        assert summary['prompt_b']['min_length'] == 15
        assert summary['prompt_b']['max_length'] == 20

    def test_generate_summary_length_difference(self):
        """Test summary calculates length difference percentage."""
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': 'A', 'response_length': 100},
            {'test_number': 1, 'prompt_version': 'B', 'response': 'B', 'response_length': 150},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        generator = ReportGenerator(client=Mock())
        summary = generator.generate_summary(result=result)

        # B is 50% longer than A
        assert summary['length_difference_pct'] == pytest.approx(50.0, abs=0.1)

    def test_generate_summary_zero_baseline(self):
        """Test summary handles zero baseline gracefully."""
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': '', 'response_length': 0},
            {'test_number': 1, 'prompt_version': 'B', 'response': 'Response', 'response_length': 8},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        generator = ReportGenerator(client=Mock())
        summary = generator.generate_summary(result=result)

        # Cannot calculate percentage with zero baseline
        assert summary['length_difference_pct'] is None

    def test_generate_summary_empty_dataframe_sections(self):
        """Test summary handles sections with no data."""
        # Only A results, no B results
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': 'Response A', 'response_length': 10},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        generator = ReportGenerator(client=Mock())
        summary = generator.generate_summary(result=result)

        assert summary['total_tests'] == 1
        assert summary['prompt_a']['avg_length'] == 10
        # B should have NaN values handled appropriately

    def test_generate_summary_negative_difference(self):
        """Test summary calculates negative percentage when B is shorter."""
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': 'A', 'response_length': 200},
            {'test_number': 1, 'prompt_version': 'B', 'response': 'B', 'response_length': 100},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='Test case', num_tests=1, results=results
        )

        generator = ReportGenerator(client=Mock())
        summary = generator.generate_summary(result=result)

        # B is 50% shorter than A
        assert summary['length_difference_pct'] == pytest.approx(-50.0, abs=0.1)

    def test_generate_report_includes_metadata(self):
        """Test generated report includes metadata header."""
        results = [
            {'test_number': 1, 'prompt_version': 'A', 'response': 'Response A'},
        ]

        result = ABTestResult(
            prompt_a='Prompt A', prompt_b='Prompt B', test_case='My test case', num_tests=1, results=results
        )

        mock_client = Mock()
        mock_client.generate_with_pro.return_value = 'Analysis content'

        generator = ReportGenerator(client=Mock())
        generator.client = mock_client

        report = generator.generate_report(result=result)

        # Should include metadata
        assert 'My test case' in report or 'test case' in report.lower()
        # Should include analysis
        assert 'Analysis content' in report
