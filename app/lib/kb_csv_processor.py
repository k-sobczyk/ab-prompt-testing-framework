"""Simple CSV batch processor for Knowledge Base snippet generation."""

import asyncio
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import pandas as pd

from app.lib.common.constants import DEFAULT_BATCH_SIZE, DEFAULT_OUTPUT_DIR, DEFAULT_TEMPERATURE_KB
from app.lib.common.errors import CSVProcessingError, InvalidPromptError
from app.lib.prompts.kb_system_prompt import KB_SYSTEM_PROMPT, kb_user_prompt
from app.lib.services.gemini import GeminiClient


class BatchResult:
    """Container for batch processing results."""

    def __init__(
        self,
        dataframe: pd.DataFrame,
        total_rows: int,
        successful_rows: int,
        failed_rows: int,
        errors: list[dict],
        processing_time: float,
    ):
        """Initialize batch result."""
        self.dataframe = dataframe
        self.total_rows = total_rows
        self.successful_rows = successful_rows
        self.failed_rows = failed_rows
        self.errors = errors
        self.processing_time = processing_time
        self.timestamp = datetime.now()

    @property
    def success_rate(self) -> float:
        """Calculate success rate as percentage."""
        if self.total_rows == 0:
            return 0.0
        return (self.successful_rows / self.total_rows) * 100

    def get_errors_dataframe(self) -> pd.DataFrame:
        """Get errors as DataFrame."""
        return pd.DataFrame(self.errors) if self.errors else pd.DataFrame()


class CSVProcessor:
    """Process CSV files to generate KB snippets for each row."""

    def __init__(self, api_key: str | None = None):
        """Initialize processor with Gemini client."""
        self.client = GeminiClient(api_key=api_key)
        self.default_system_prompt = KB_SYSTEM_PROMPT

    async def _generate_snippet(self, text: str, system_prompt: str | None, temperature: float) -> str:
        """Generate KB snippet for a single text."""
        if not text.strip():
            raise InvalidPromptError('Text cannot be empty')

        prompt = system_prompt or self.default_system_prompt
        user_prompt = kb_user_prompt(text)

        snippet = await self.client.generate_with_flash_async(
            prompt=user_prompt, system_instruction=prompt, temperature=temperature
        )
        return snippet

    async def _process_row(
        self, row_index: int, text: str, system_prompt: str | None, temperature: float
    ) -> tuple[int, str | None, str | None]:
        """Process a single row and return (row_index, result, error)."""
        try:
            if pd.isna(text) or not str(text).strip():
                return row_index, None, 'Empty or null text'

            snippet = await self._generate_snippet(str(text), system_prompt, temperature)
            return row_index, snippet, None

        except InvalidPromptError as e:
            return row_index, None, f'Invalid input: {str(e)}'
        except Exception as e:
            return row_index, None, f'Processing error: {str(e)}'

    async def _process_batch(
        self, rows: list[tuple[int, str]], system_prompt: str | None, temperature: float
    ) -> list[tuple[int, str | None, str | None]]:
        """Process a batch of rows in parallel."""
        tasks = [self._process_row(idx, text, system_prompt, temperature) for idx, text in rows]
        return await asyncio.gather(*tasks)

    def _chunk_rows(self, df: pd.DataFrame, text_column: str, batch_size: int) -> list[list[tuple[int, str]]]:
        """Split DataFrame into batches of (row_index, text) tuples."""
        rows: list[tuple[int, str]] = []
        for idx_val, row in df.iterrows():
            # Cast idx to int (iterrows returns Hashable)
            idx = int(idx_val) if isinstance(idx_val, int | float) else hash(idx_val)
            # Extract scalar value from row - row[col] returns scalar for Series
            cell_value = row[text_column]
            # Convert to string, handling None/NaN
            try:
                text = (
                    ''
                    if cell_value is None or (isinstance(cell_value, float) and pd.isna(cell_value))
                    else str(cell_value)
                )
            except (TypeError, ValueError):
                text = ''
            rows.append((idx, text))
        return [rows[i : i + batch_size] for i in range(0, len(rows), batch_size)]

    async def process_csv_async(
        self,
        df: pd.DataFrame,
        text_column: str,
        output_column: str = 'kb_snippet',
        error_column: str = 'kb_error',
        system_prompt: str | None = None,
        temperature: float = DEFAULT_TEMPERATURE_KB,
        batch_size: int = DEFAULT_BATCH_SIZE,
        progress_callback: Callable[[int, int], None] | None = None,
    ) -> BatchResult:
        """Process CSV DataFrame asynchronously.

        Args:
            df: Input DataFrame
            text_column: Column name containing text to process
            output_column: Column name for generated snippets
            error_column: Column name for error messages
            system_prompt: Custom system prompt (optional)
            temperature: Temperature for generation
            batch_size: Number of rows to process in parallel
            progress_callback: Callback function(current, total) for progress updates

        Returns:
            BatchResult containing processed DataFrame and statistics
        """
        start_time = datetime.now()

        # Validate
        if df.empty:
            raise CSVProcessingError('CSV file is empty')
        if text_column not in df.columns:
            raise CSVProcessingError(f'Column "{text_column}" not found')

        # Prepare result DataFrame
        result_df = df.copy()
        result_df[output_column] = None
        result_df[error_column] = None

        # Process in batches
        chunks = self._chunk_rows(result_df, text_column, batch_size)
        total_rows = len(result_df)
        processed_rows = 0
        successful_rows = 0
        errors = []

        for chunk in chunks:
            batch_results = await self._process_batch(chunk, system_prompt, temperature)

            for row_idx, snippet, error in batch_results:
                if error is None and snippet:
                    result_df.at[row_idx, output_column] = snippet
                    successful_rows += 1
                else:
                    result_df.at[row_idx, error_column] = error or 'Unknown error'
                    errors.append({'row_index': row_idx, 'error': error or 'Unknown error'})

                processed_rows += 1
                if progress_callback:
                    progress_callback(processed_rows, total_rows)

        processing_time = (datetime.now() - start_time).total_seconds()

        return BatchResult(
            dataframe=result_df,
            total_rows=total_rows,
            successful_rows=successful_rows,
            failed_rows=len(errors),
            errors=errors,
            processing_time=processing_time,
        )

    def save_result(
        self, result: BatchResult, filename: str | None = None, output_dir: str = DEFAULT_OUTPUT_DIR
    ) -> str:
        """Save batch result to CSV file.

        Args:
            result: BatchResult object
            filename: Output filename (auto-generated if None)
            output_dir: Output directory path

        Returns:
            Path to saved CSV file
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        if not filename:
            timestamp = result.timestamp.strftime('%Y%m%d_%H%M%S')
            filename = f'kb_batch_{timestamp}.csv'

        file_path = output_path / filename
        result.dataframe.to_csv(str(file_path), index=False, encoding='utf-8')

        # Save error log if there are errors
        if result.errors:
            error_filename = filename.replace('.csv', '_errors.csv')
            error_file_path = output_path / error_filename
            result.get_errors_dataframe().to_csv(str(error_file_path), index=False, encoding='utf-8')

        return str(file_path)

    async def retry_failed_async(
        self,
        result: BatchResult,
        text_column: str,
        output_column: str = 'kb_snippet',
        error_column: str = 'kb_error',
        system_prompt: str | None = None,
        temperature: float = DEFAULT_TEMPERATURE_KB,
        batch_size: int = DEFAULT_BATCH_SIZE,
        progress_callback: Callable[[int, int], None] | None = None,
    ) -> BatchResult:
        """Retry processing for failed rows only.

        Args:
            result: Previous BatchResult with failures
            text_column: Column name containing text to process
            output_column: Column name for generated snippets
            error_column: Column name for error messages
            system_prompt: Custom system prompt (optional)
            temperature: Temperature for generation
            batch_size: Number of rows to process in parallel
            progress_callback: Callback function(current, total) for progress updates

        Returns:
            New BatchResult with updated DataFrame
        """
        # Get failed rows
        failed_mask = result.dataframe[error_column].notna()
        failed_df_temp = result.dataframe[failed_mask].copy()

        if failed_df_temp.empty:
            return result

        # Ensure DataFrame type
        failed_df: pd.DataFrame = (
            failed_df_temp if isinstance(failed_df_temp, pd.DataFrame) else pd.DataFrame(failed_df_temp)
        )
        failed_df[error_column] = None

        # Retry failed rows
        retry_result = await self.process_csv_async(
            df=failed_df,
            text_column=text_column,
            output_column=output_column,
            error_column=error_column,
            system_prompt=system_prompt,
            temperature=temperature,
            batch_size=batch_size,
            progress_callback=progress_callback,
        )

        # Merge back
        merged_df = result.dataframe.copy()
        merged_df.update(retry_result.dataframe)

        # Recalculate stats
        successful_rows = merged_df[output_column].notna().sum()
        failed_rows = merged_df[error_column].notna().sum()
        total_errors = [
            {'row_index': idx, 'error': merged_df.at[idx, error_column]}
            for idx in merged_df.index
            if pd.notna(merged_df.at[idx, error_column])
        ]

        return BatchResult(
            dataframe=merged_df,
            total_rows=len(merged_df),
            successful_rows=int(successful_rows),
            failed_rows=int(failed_rows),
            errors=total_errors,
            processing_time=result.processing_time + retry_result.processing_time,
        )
