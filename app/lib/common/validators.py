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
