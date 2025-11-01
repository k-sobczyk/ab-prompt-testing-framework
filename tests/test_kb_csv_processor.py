"""Tests for CSV batch processor."""

import pandas as pd
import pytest

from app.lib.kb_csv_processor import BatchResult, CSVProcessor


class TestBatchResult:
    """Tests for BatchResult class."""

    def test_success_rate_calculation(self):
        """Test success rate percentage calculation."""
        df = pd.DataFrame({'text': ['a', 'b', 'c']})
        result = BatchResult(
            dataframe=df,
            total_rows=10,
            successful_rows=8,
            failed_rows=2,
            errors=[],
            processing_time=1.0,
        )
        assert result.success_rate == 80.0

    def test_success_rate_zero_rows(self):
        """Test success rate with zero rows."""
        df = pd.DataFrame()
        result = BatchResult(
            dataframe=df,
            total_rows=0,
            successful_rows=0,
            failed_rows=0,
            errors=[],
            processing_time=0.0,
        )
        assert result.success_rate == 0.0

    def test_get_errors_dataframe(self):
        """Test error DataFrame generation."""
        df = pd.DataFrame({'text': ['a', 'b']})
        errors = [
            {'row_index': 0, 'error': 'Test error 1'},
            {'row_index': 1, 'error': 'Test error 2'},
        ]
        result = BatchResult(
            dataframe=df,
            total_rows=2,
            successful_rows=0,
            failed_rows=2,
            errors=errors,
            processing_time=1.0,
        )
        error_df = result.get_errors_dataframe()
        assert len(error_df) == 2
        assert 'row_index' in error_df.columns
        assert 'error' in error_df.columns


class TestCSVProcessor:
    """Tests for CSVProcessor class."""

    def test_chunk_rows(self):
        """Test row chunking."""
        processor = CSVProcessor()
        df = pd.DataFrame({'text': ['a', 'b', 'c', 'd', 'e']})
        chunks = processor._chunk_rows(df, 'text', batch_size=2)

        assert len(chunks) == 3
        assert len(chunks[0]) == 2
        assert len(chunks[1]) == 2
        assert len(chunks[2]) == 1

    def test_chunk_rows_with_empty_values(self):
        """Test row chunking with None/NaN values."""
        processor = CSVProcessor()
        df = pd.DataFrame({'text': ['a', None, 'c', float('nan')]})
        chunks = processor._chunk_rows(df, 'text', batch_size=2)

        assert len(chunks) == 2
        # Should convert None/NaN to empty strings
        assert chunks[0][1][1] == ''
        assert chunks[1][1][1] == ''

    @pytest.mark.asyncio
    async def test_process_csv_async_empty(self):
        """Test processing empty DataFrame raises error."""
        processor = CSVProcessor()
        df = pd.DataFrame()

        with pytest.raises(Exception, match='CSV file is empty'):
            await processor.process_csv_async(df, 'text')

    @pytest.mark.asyncio
    async def test_process_csv_async_missing_column(self):
        """Test processing with missing column raises error."""
        processor = CSVProcessor()
        df = pd.DataFrame({'col1': ['a', 'b']})

        with pytest.raises(Exception, match='Column "text" not found'):
            await processor.process_csv_async(df, 'text')
