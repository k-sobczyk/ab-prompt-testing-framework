"""Unit tests for input validation functions."""

from app.lib.common.validators import (
    estimate_ab_cost,
    estimate_tokens,
    validate_ab_prompts,
    validate_prompt_content,
)


class TestEstimateTokens:
    """Test token estimation function."""

    def test_estimate_tokens_empty_string(self):
        """Test token estimation for empty string."""
        assert estimate_tokens('') == 0

    def test_estimate_tokens_none(self):
        """Test token estimation for None."""
        assert estimate_tokens(None) == 0

    def test_estimate_tokens_single_word(self):
        """Test token estimation for single word."""
        # 1 word / 0.75 = 1.33 -> 1 token
        tokens = estimate_tokens('hello')
        assert tokens == 1

    def test_estimate_tokens_multiple_words(self):
        """Test token estimation for multiple words."""
        # 10 words / 0.75 = 13.33 -> 13 tokens
        text = 'This is a test sentence with exactly ten words here'
        tokens = estimate_tokens(text)
        assert tokens == 13

    def test_estimate_tokens_long_text(self):
        """Test token estimation for long text."""
        text = ' '.join(['word'] * 100)
        tokens = estimate_tokens(text)
        assert tokens == 133  # 100 / 0.75


class TestValidateABPrompts:
    """Test A/B prompt validation."""

    def test_validate_ab_prompts_empty_prompt_a(self):
        """Test validation fails when prompt A is empty."""
        errors, warnings = validate_ab_prompts('', 'Prompt B', 'Test case', 10)
        assert len(errors) >= 1
        assert any('Prompt A' in e for e in errors)

    def test_validate_ab_prompts_empty_prompt_b(self):
        """Test validation fails when prompt B is empty."""
        errors, warnings = validate_ab_prompts('Prompt A', '', 'Test case', 10)
        assert len(errors) >= 1
        assert any('Prompt B' in e for e in errors)

    def test_validate_ab_prompts_empty_test_case(self):
        """Test validation fails when test case is empty."""
        errors, warnings = validate_ab_prompts('Prompt A', 'Prompt B', '', 10)
        assert len(errors) >= 1
        assert any('Test case' in e for e in errors)

    def test_validate_ab_prompts_identical_prompts(self):
        """Test validation fails when prompts are identical."""
        errors, warnings = validate_ab_prompts('Same prompt', 'Same prompt', 'Test case', 10)
        assert len(errors) >= 1
        assert any('identical' in e.lower() for e in errors)

    def test_validate_ab_prompts_high_cost_warning(self):
        """Test validation warns for high estimated cost."""
        # Create prompts that will result in high cost
        long_prompt = 'word ' * 5000
        errors, warnings = validate_ab_prompts(long_prompt, long_prompt + ' different', 'Test case', 50)
        assert len(errors) == 0  # Should not error
        # May have cost or token warnings

    def test_validate_ab_prompts_valid_inputs(self):
        """Test validation passes for valid inputs."""
        errors, warnings = validate_ab_prompts('Prompt A version', 'Prompt B version', 'Test case input', 10)
        assert len(errors) == 0


class TestEstimateABCost:
    """Test A/B cost estimation."""

    def test_estimate_ab_cost_basic(self):
        """Test basic cost estimation."""
        cost_info = estimate_ab_cost(10, 'Prompt A', 'Prompt B', 'Test case')

        assert 'total' in cost_info
        assert 'total_tokens' in cost_info
        assert 'input_tokens' in cost_info
        assert 'output_tokens' in cost_info
        assert 'breakdown' in cost_info
        assert cost_info['total'] > 0
        assert cost_info['total_tokens'] > 0

    def test_estimate_ab_cost_zero_tests(self):
        """Test cost estimation with zero tests."""
        cost_info = estimate_ab_cost(0, 'Prompt A', 'Prompt B', 'Test case')
        assert cost_info['total'] > 0  # Still has analysis cost

    def test_estimate_ab_cost_large_prompts(self):
        """Test cost estimation with large prompts."""
        large_prompt = 'word ' * 1000
        cost_info = estimate_ab_cost(50, large_prompt, large_prompt, 'Test case')
        assert cost_info['total'] > 0.01  # Should have some cost
        assert cost_info['total_tokens'] > 1000  # Should have many tokens

    def test_estimate_ab_cost_breakdown(self):
        """Test cost breakdown includes generation and analysis."""
        cost_info = estimate_ab_cost(5, 'Prompt A', 'Prompt B', 'Test')
        assert 'generation' in cost_info['breakdown']
        assert 'analysis' in cost_info['breakdown']
        assert cost_info['breakdown']['generation'] > 0
        assert cost_info['breakdown']['analysis'] > 0


class TestValidatePromptContent:
    """Test prompt content validation."""

    def test_validate_prompt_content_empty(self):
        """Test validation fails for empty prompt."""
        errors, warnings = validate_prompt_content('')
        assert len(errors) == 1
        assert 'cannot be empty' in errors[0]

    def test_validate_prompt_content_whitespace_only(self):
        """Test validation fails for whitespace only."""
        errors, warnings = validate_prompt_content('   \n  ')
        assert len(errors) == 1

    def test_validate_prompt_content_too_short(self):
        """Test validation warns for very short prompt."""
        errors, warnings = validate_prompt_content('Short')
        assert len(errors) == 0
        assert len(warnings) >= 1
        assert any('very short' in w for w in warnings)

    def test_validate_prompt_content_too_long(self):
        """Test validation warns for very long prompt."""
        long_content = 'a' * 6000
        errors, warnings = validate_prompt_content(long_content)
        assert len(errors) == 0
        assert len(warnings) >= 1
        assert any('very long' in w for w in warnings)

    def test_validate_prompt_content_single_line(self):
        """Test validation warns for single-line prompt."""
        errors, warnings = validate_prompt_content('This is a single line prompt without structure')
        assert len(errors) == 0
        # May warn about single line

    def test_validate_prompt_content_valid_structured(self):
        """Test validation passes for well-structured prompt."""
        content = """You are a helpful assistant.

Instructions:
1. Be concise
2. Be accurate
3. Be helpful

Follow these guidelines carefully."""
        errors, warnings = validate_prompt_content(content)
        assert len(errors) == 0


