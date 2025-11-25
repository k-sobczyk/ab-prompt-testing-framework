"""Unit tests for report generation module."""

from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from app.lib.report_generator import ReportGenerator
from app.lib.variant_tester import TestResult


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
        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}
        results = [
            {
                'test_number': 1,
                'prompt_version': 'variant_1',
                'prompt': 'Prompt 1',
                'test_case': 'Test case',
                'response': 'Response 1',
                'response_length': 10,
                'timestamp': '2025-01-01T00:00:00',
            },
            {
                'test_number': 1,
                'prompt_version': 'variant_2',
                'prompt': 'Prompt 2',
                'test_case': 'Test case',
                'response': 'Response 2',
                'response_length': 10,
                'timestamp': '2025-01-01T00:00:01',
            },
        ]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

        generator = ReportGenerator(client=Mock())
        prompt = generator._prepare_analysis_prompt(result=result, custom_instructions=None)

        assert 'Prompt 1' in prompt
        assert 'Prompt 2' in prompt
        assert 'Test case' in prompt
        assert 'test_number' in prompt
        assert 'prompt_version' in prompt

    def test_prepare_analysis_prompt_custom_instructions(self):
        """Test preparing analysis prompt with custom instructions."""
        prompts = {'variant_1': 'Prompt 1'}
        results = [
            {'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'},
        ]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

        generator = ReportGenerator(client=Mock())
        custom_instructions = 'Focus on response length and quality'
        prompt = generator._prepare_analysis_prompt(result=result, custom_instructions=custom_instructions)

        assert 'Focus on response length and quality' in prompt

    def test_generate_report_success(self):
        """Test successful report generation."""
        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}
        results = [
            {'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'},
            {'test_number': 1, 'prompt_version': 'variant_2', 'response': 'Response 2'},
        ]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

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
        prompts = {'variant_1': 'Prompt 1'}
        result = TestResult(prompts=prompts, test_case='Test case', num_tests=0, results=[])

        generator = ReportGenerator(client=Mock())

        with pytest.raises(ValueError, match='No test results'):
            generator.generate_report(result=result)

    def test_generate_report_api_error(self):
        """Test report generation handles API errors."""
        prompts = {'variant_1': 'Prompt 1'}
        results = [{'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'}]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

        mock_client = Mock()
        mock_client.generate_with_pro.side_effect = Exception('API timeout')

        generator = ReportGenerator(client=mock_client)

        with pytest.raises(Exception, match='Failed to generate report'):
            generator.generate_report(result=result)

    def test_generate_report_custom_temperature(self):
        """Test report generation uses custom temperature."""
        prompts = {'variant_1': 'Prompt 1'}
        results = [{'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'}]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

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
        assert 'variant_analysis_report' in Path(saved_path).name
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
        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}
        results = [
            {'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'},
            {'test_number': 1, 'prompt_version': 'variant_2', 'response': 'Response 2'},
        ]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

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
        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}
        results = [
            {'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Short 1', 'response_length': 7},
            {'test_number': 2, 'prompt_version': 'variant_1', 'response': 'Medium 1', 'response_length': 8},
            {'test_number': 1, 'prompt_version': 'variant_2', 'response': 'Very long 2 response', 'response_length': 20},
            {'test_number': 2, 'prompt_version': 'variant_2', 'response': 'Another long 2', 'response_length': 15},
        ]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=2, results=results)

        generator = ReportGenerator(client=Mock())
        summary = generator.generate_summary(result=result)

        assert summary['total_tests'] == 2
        assert summary['num_variants'] == 2
        assert 'variants' in summary
        assert 'variant_1' in summary['variants']
        assert 'variant_2' in summary['variants']
        assert summary['variants']['variant_1']['avg_length'] == 7.5  # (7 + 8) / 2
        assert summary['variants']['variant_2']['avg_length'] == 17.5  # (20 + 15) / 2
        assert summary['variants']['variant_1']['min_length'] == 7
        assert summary['variants']['variant_1']['max_length'] == 8
        assert summary['variants']['variant_2']['min_length'] == 15
        assert summary['variants']['variant_2']['max_length'] == 20

    def test_generate_summary_empty_variant_results(self):
        """Test summary handles variant with no data."""
        prompts = {'variant_1': 'Prompt 1', 'variant_2': 'Prompt 2'}
        # Only variant_1 has results
        results = [
            {'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1', 'response_length': 10},
        ]

        result = TestResult(prompts=prompts, test_case='Test case', num_tests=1, results=results)

        generator = ReportGenerator(client=Mock())
        summary = generator.generate_summary(result=result)

        assert summary['total_tests'] == 1
        assert summary['num_variants'] == 2
        assert summary['variants']['variant_1']['avg_length'] == 10
        # variant_2 should have 0 values
        assert summary['variants']['variant_2']['avg_length'] == 0.0

    def test_generate_report_includes_metadata(self):
        """Test generated report includes metadata header."""
        prompts = {'variant_1': 'Prompt 1'}
        results = [
            {'test_number': 1, 'prompt_version': 'variant_1', 'response': 'Response 1'},
        ]

        result = TestResult(prompts=prompts, test_case='My test case', num_tests=1, results=results)

        mock_client = Mock()
        mock_client.generate_with_pro.return_value = 'Analysis content'

        generator = ReportGenerator(client=Mock())
        generator.client = mock_client

        report = generator.generate_report(result=result)

        # Should include metadata
        assert 'My test case' in report or 'test case' in report.lower()
        # Should include analysis
        assert 'Analysis content' in report
