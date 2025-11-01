"""Input validation functions for AB testing framework."""

from app.lib.common.constants import (
    FLASH_INPUT_COST,
    FLASH_OUTPUT_COST,
    MAX_INPUT_LENGTH_KB,
    MAX_TOKENS_WARNING,
    MIN_INPUT_LENGTH_KB,
    PRO_OUTPUT_COST,
)


def estimate_tokens(text: str) -> int:
    """Estimate token count from text (rough approximation: 1 token ≈ 0.75 words)."""
    if not text:
        return 0
    words = len(text.split())
    return int(words / 0.75)


def validate_kb_input(text: str) -> tuple[list[str], list[str]]:
    """Validate Knowledge Base input text.

    Returns:
        tuple: (errors, warnings) - lists of validation messages
    """
    errors = []
    warnings = []

    if not text or not text.strip():
        errors.append('Input text cannot be empty')
        return errors, warnings

    char_count = len(text)
    est_tokens = estimate_tokens(text)

    # Check minimum length
    if char_count < MIN_INPUT_LENGTH_KB:
        warnings.append(
            f'Text is very short ({char_count} chars). KB generation works best with at least {MIN_INPUT_LENGTH_KB} characters.'
        )

    # Check maximum length
    if char_count > MAX_INPUT_LENGTH_KB:
        warnings.append(
            f'Text is very long ({char_count:,} chars). May be truncated or result in high API costs. Consider splitting into smaller sections.'
        )

    # Token warning
    if est_tokens > MAX_TOKENS_WARNING:
        warnings.append(
            f'Estimated ~{est_tokens:,} tokens. This may exceed API limits or incur significant costs. Consider reducing input length.'
        )

    return errors, warnings


def validate_ab_prompts(prompt_a: str, prompt_b: str, test_case: str, num_tests: int) -> tuple[list[str], list[str]]:
    """Validate A/B testing inputs.

    Returns:
        tuple: (errors, warnings) - lists of validation messages
    """
    errors = []
    warnings = []

    # Check for empty inputs
    if not prompt_a or not prompt_a.strip():
        errors.append('Prompt A cannot be empty')

    if not prompt_b or not prompt_b.strip():
        errors.append('Prompt B cannot be empty')

    if not test_case or not test_case.strip():
        errors.append('Test case cannot be empty')

    # Check if prompts are identical
    if prompt_a and prompt_b and prompt_a.strip() == prompt_b.strip():
        errors.append('Prompt A and Prompt B are identical. A/B testing requires two different prompts to compare.')

    # Estimate cost
    if prompt_a and prompt_b and test_case and num_tests > 0:
        cost_info = estimate_ab_cost(num_tests, prompt_a, prompt_b, test_case)

        if cost_info['total'] > 0.50:
            warnings.append(f'Estimated API cost: ${cost_info["total"]:.4f}. This will make {num_tests * 2} API calls.')

        if cost_info['total_tokens'] > MAX_TOKENS_WARNING:
            warnings.append(f'Estimated ~{cost_info["total_tokens"]:,} tokens. This is a large test run.')

    return errors, warnings


def estimate_ab_cost(num_tests: int, prompt_a: str, prompt_b: str, test_case: str) -> dict:
    """Estimate API cost for A/B testing.

    Returns:
        dict with keys: total, total_tokens, input_tokens, output_tokens, breakdown
    """
    # Estimate input tokens per test
    prompt_a_tokens = estimate_tokens(prompt_a)
    prompt_b_tokens = estimate_tokens(prompt_b)
    test_case_tokens = estimate_tokens(test_case)

    # Each test sends the prompt + test case
    input_tokens_per_test_a = prompt_a_tokens + test_case_tokens
    input_tokens_per_test_b = prompt_b_tokens + test_case_tokens

    # Total input tokens (N tests × 2 prompts)
    total_input_tokens = (input_tokens_per_test_a + input_tokens_per_test_b) * num_tests

    # Assume average output response is ~500 tokens
    avg_output_tokens_per_response = 500
    total_output_tokens = avg_output_tokens_per_response * num_tests * 2

    # Calculate generation cost (using Flash model)
    generation_input_cost = (total_input_tokens / 1000) * FLASH_INPUT_COST
    generation_output_cost = (total_output_tokens / 1000) * FLASH_OUTPUT_COST
    generation_cost = generation_input_cost + generation_output_cost

    # Analysis cost (Pro model, ~2000 tokens output)
    analysis_cost = (2000 / 1000) * PRO_OUTPUT_COST

    # Total cost
    total_cost = generation_cost + analysis_cost

    return {
        'total': total_cost,
        'total_tokens': total_input_tokens + total_output_tokens,
        'input_tokens': total_input_tokens,
        'output_tokens': total_output_tokens,
        'breakdown': {
            'generation': generation_cost,
            'analysis': analysis_cost,
        },
    }


def validate_prompt_content(content: str) -> tuple[list[str], list[str]]:
    """Validate prompt content (for Prompt Manager).

    Returns:
        tuple: (errors, warnings) - lists of validation messages
    """
    errors = []
    warnings = []

    if not content or not content.strip():
        errors.append('Prompt content cannot be empty')
        return errors, warnings

    char_count = len(content)
    line_count = len(content.split('\n'))

    # Check length
    if char_count < 50:
        warnings.append('Prompt is very short. Consider adding more detailed instructions for better results.')

    if char_count > 5000:
        warnings.append('Prompt is very long. Extremely detailed prompts may not always improve results.')

    # Check structure
    if line_count == 1:
        warnings.append('Single-line prompt. Consider adding structure (numbered points, sections) for clarity.')

    return errors, warnings


def validate_csv_file(uploaded_file) -> tuple[list[str], list[str]]:
    """Validate uploaded CSV file.

    Args:
        uploaded_file: File-like object from file uploader

    Returns:
        tuple: (errors, warnings) - lists of validation messages
    """
    from app.lib.common.constants import MAX_CSV_FILE_SIZE_MB

    errors = []
    warnings = []

    if uploaded_file is None:
        errors.append('No file uploaded')
        return errors, warnings

    # Check file size
    file_size_mb = uploaded_file.size / (1024 * 1024)
    if file_size_mb > MAX_CSV_FILE_SIZE_MB:
        errors.append(f'File too large ({file_size_mb:.2f} MB). Maximum size is {MAX_CSV_FILE_SIZE_MB} MB.')

    # Check file extension
    if not uploaded_file.name.endswith('.csv'):
        errors.append('File must be a CSV file (.csv extension)')

    return errors, warnings


def validate_csv_batch_input(df, text_column: str) -> tuple[list[str], list[str]]:
    """Validate CSV DataFrame and text column for batch processing.

    Args:
        df: pandas DataFrame
        text_column: Name of column containing text to process

    Returns:
        tuple: (errors, warnings) - lists of validation messages
    """
    from app.lib.common.constants import MAX_CSV_ROWS

    errors = []
    warnings = []

    # Check if DataFrame is empty
    if df.empty:
        errors.append('CSV file is empty')
        return errors, warnings

    # Check if column exists
    if text_column not in df.columns:
        errors.append(f'Column "{text_column}" not found in CSV. Available columns: {", ".join(df.columns)}')
        return errors, warnings

    # Check for non-null values in text column
    non_null_count = df[text_column].notna().sum()
    if non_null_count == 0:
        errors.append(f'Column "{text_column}" has no valid text values')
        return errors, warnings

    # Check number of rows
    total_rows = len(df)
    if total_rows > MAX_CSV_ROWS:
        errors.append(
            f'Too many rows ({total_rows:,}). Maximum allowed is {MAX_CSV_ROWS:,}. Please split your CSV file.'
        )

    # Warnings for large batches
    if total_rows > 1000:
        warnings.append(f'Large batch ({total_rows:,} rows). Processing may take several minutes.')

    # Estimate cost
    valid_texts = df[text_column].dropna().astype(str)
    if len(valid_texts) > 0:
        # Rough token estimation
        total_chars = valid_texts.str.len().sum()
        estimated_tokens = int(total_chars / 4)  # Rough approximation: 1 token ≈ 4 characters

        # Calculate cost (Flash model)
        # Assume average output of 200 tokens per snippet
        output_tokens = len(valid_texts) * 200
        input_cost = (estimated_tokens / 1000) * FLASH_INPUT_COST
        output_cost = (output_tokens / 1000) * FLASH_OUTPUT_COST
        total_cost = input_cost + output_cost

        if total_cost > 1.0:
            warnings.append(f'Estimated API cost: ${total_cost:.2f}. This is a large batch operation.')
        elif total_cost > 0.10:
            warnings.append(f'Estimated API cost: ${total_cost:.2f}')

        if estimated_tokens > MAX_TOKENS_WARNING:
            warnings.append(
                f'Estimated ~{estimated_tokens:,} input tokens. Very large batch - consider splitting if you encounter issues.'
            )

    # Check for very long texts
    if len(valid_texts) > 0:
        max_length = valid_texts.str.len().max()
        if max_length > 10000:
            warnings.append(
                f'Some texts are very long (max: {max_length:,} chars). This may result in high API costs or token limit errors.'
            )

    # Check for empty cells
    null_count = df[text_column].isna().sum()
    if null_count > 0:
        warnings.append(
            f'{null_count} rows have empty/null values in column "{text_column}". These rows will be skipped.'
        )

    return errors, warnings
