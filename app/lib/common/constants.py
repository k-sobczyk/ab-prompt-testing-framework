"""Application constants for A/B testing framework."""

# A/B Testing limits
MIN_TESTS = 1
MAX_TESTS = 50

# Temperature defaults
DEFAULT_TEMPERATURE_TESTING = 0.7

# Gemini model names
GEMINI_2_0_FLASH_MODEL = 'gemini-2.0-flash'
GEMINI_FLASH_MODEL = 'gemini-2.5-flash'
GEMINI_PRO_MODEL = 'gemini-2.5-pro'

# Google Cloud Platform configuration for Vertex AI
GCP_PROJECT_ID = 'inpost-ifr-pl-dev-ai-tts-vbot'  # Replace with your GCP project ID
GCP_LOCATION = 'europe-central2'  # Replace with your preferred GCP location

# Default directories
DEFAULT_OUTPUT_DIR = 'data'

# Input validation limits
MAX_TOKENS_WARNING = 10000  # warn if estimated tokens exceed this

# Cost estimation (per 1K tokens) - Gemini pricing as of 2025
FLASH_INPUT_COST = 0.00001875
FLASH_OUTPUT_COST = 0.000075
PRO_INPUT_COST = 0.00125
PRO_OUTPUT_COST = 0.00500

# Prompt Manager
MAX_CUSTOM_PROMPTS = 50  # maximum number of custom saved prompts
PROMPT_VERSION_HISTORY_LIMIT = 5  # number of prompt versions to keep

# Retry configuration for API calls
MAX_RETRIES = 5  # Maximum number of retry attempts
INITIAL_RETRY_DELAY = 1.0  # Initial delay in seconds
MAX_RETRY_DELAY = 60.0  # Maximum delay in seconds
BACKOFF_MULTIPLIER = 2.0  # Exponential backoff multiplier
