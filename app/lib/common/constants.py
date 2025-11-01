"""Application constants for A/B testing framework."""

# A/B Testing limits
MIN_TESTS = 1
MAX_TESTS = 50

# Temperature defaults
DEFAULT_TEMPERATURE_KB = 0.7
DEFAULT_TEMPERATURE_REPORT = 0.5
DEFAULT_TEMPERATURE_TESTING = 0.7

# Gemini model names
GEMINI_FLASH_MODEL = 'gemini-2.5-flash'
GEMINI_PRO_MODEL = 'gemini-2.5-pro'

# Default directories
DEFAULT_OUTPUT_DIR = 'data'
DEFAULT_REPORT_DIR = 'reports'

# Input validation limits
MIN_INPUT_LENGTH_KB = 100  # minimum chars for KB input
MAX_INPUT_LENGTH_KB = 50000  # maximum chars for KB input
MAX_TOKENS_WARNING = 10000  # warn if estimated tokens exceed this

# Cost estimation (per 1K tokens) - Gemini pricing as of 2025
FLASH_INPUT_COST = 0.00001875
FLASH_OUTPUT_COST = 0.000075
PRO_INPUT_COST = 0.00125
PRO_OUTPUT_COST = 0.00500

# Prompt Manager
MAX_CUSTOM_PROMPTS = 50  # maximum number of custom saved prompts
PROMPT_VERSION_HISTORY_LIMIT = 5  # number of prompt versions to keep
CUSTOM_PROMPTS_DIR = 'data/prompts'  # directory for custom prompt storage

# CSV Batch Processing
MAX_CSV_ROWS = 10000  # maximum number of rows to process in one batch
DEFAULT_BATCH_SIZE = 5  # default number of rows to process in parallel
MAX_CSV_FILE_SIZE_MB = 10  # maximum CSV file size in megabytes
CSV_OUTPUT_COLUMN_DEFAULT = 'kb_snippet'  # default name for output column
CSV_ERROR_COLUMN = 'kb_error'  # column name for storing processing errors
