"""Custom exceptions for A/B testing framework."""


class GeminiAPIError(Exception):
    """Base exception for Gemini API errors."""

    pass


class EmptyResponseError(GeminiAPIError):
    """Raised when Gemini API returns empty or filtered response."""

    pass


class InvalidPromptError(ValueError):
    """Raised when prompt validation fails."""

    pass


class TestExecutionError(Exception):
    """Raised when A/B test execution fails."""

    pass


class CSVProcessingError(Exception):
    """Raised when CSV batch processing fails."""

    pass
