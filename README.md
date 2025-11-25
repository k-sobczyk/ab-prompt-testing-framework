# 🧪 Variant Prompt Testing Framework

A lightweight Python framework for testing multiple LLM prompt variants with statistical analysis and AI-powered recommendations. Built with Google Gemini 2.0 Flash and 2.0 Pro.

## 🎯 What It Does

Test and compare **any number** of prompt variants (not just A/B!) to find the best performing version for your use case:

- **N-Variant Testing** - Compare 2, 3, 5, or more prompt variants simultaneously
- **Parallel Execution** - All tests run asynchronously for maximum performance
- **AI-Powered Analysis** - Get detailed recommendations from Gemini Pro
- **Simple Configuration** - Edit prompts in Python files, run tests via script

## ⚡ Quick Start

### Prerequisites
- Python 3.12+
- **uv** package manager
- **Authentication:** Choose one of:
  - Google Gemini API key ([Get one here](https://aistudio.google.com/apikey))
  - Google Cloud account with ADC (Application Default Credentials)

### Installation

```bash
# Clone repository
git clone <your-repo-url>
cd ab-prompt-testing-framework

# Create virtual environment with uv
uv venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install dependencies
make install

# Configure authentication
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY from https://aistudio.google.com/apikey
```

## 🚀 Usage

### 1. Create Your Prompt Variants

Create Python files in `app/lib/prompts/variants/` for each variant you want to test:

**`app/lib/prompts/variants/variant_1.py`:**
```python
"""Variant 1: Professional and formal tone."""

PROMPT = """You are a professional customer support assistant for an e-commerce company.

Your responsibilities:
- Provide accurate, detailed information about company policies
- Maintain a formal and professional tone in all communications
- Be thorough and precise in your responses

When handling inquiries:
1. Acknowledge the customer's concern
2. Provide clear, actionable information
3. Offer additional assistance if needed
"""

DESCRIPTION = "Professional and formal customer support"
TAGS = ["formal", "professional", "detailed"]
```

**`app/lib/prompts/variants/variant_2.py`:**
```python
"""Variant 2: Friendly and conversational tone."""

PROMPT = """You are a friendly customer support assistant for an e-commerce company.

Your approach:
- Be warm, approachable, and empathetic
- Use conversational language to create a personal connection
- Show genuine care for the customer's situation
- Keep responses concise but helpful
"""

DESCRIPTION = "Friendly and conversational customer support"
TAGS = ["friendly", "conversational", "empathetic"]
```

### 2. Configure Your Test

Edit `run_tests.py` to configure your test parameters:

```python
# Test case / scenario to evaluate
TEST_CASE = """Customer inquiry: "I received my laptop 3 days ago and it arrived with a
cracked screen. I need this for work urgently. What should I do?"
"""

# Number of test iterations to run for each variant
NUM_TESTS = 10

# Temperature for model generation (0.0 = deterministic, 1.0 = creative)
TEMPERATURE = 0.7

# Variants directory (where your variant_*.py files are located)
VARIANTS_DIR = Path('app/lib/prompts/variants')

# Whether to generate AI analysis report
GENERATE_ANALYSIS = True
```

### 3. Run Tests

```bash
python run_tests.py
```

**Output:**
```
================================================================================
VARIANT PROMPT TESTING FRAMEWORK
================================================================================

Loading variants from: app/lib/prompts/variants
✓ Loaded 2 variants: variant_1, variant_2

Test Configuration:
  • Test case: Customer inquiry: "I received my laptop 3 days ago...
  • Number of tests per variant: 10
  • Temperature: 0.7
  • Total API calls: 20

Initializing Gemini client...
✓ Client initialized

Running tests...
--------------------------------------------------------------------------------
Progress: 1/20 (5.0%)
Progress: 2/20 (10.0%)
...
Progress: 20/20 (100.0%)
--------------------------------------------------------------------------------
✓ Tests completed

Saving results...
✓ Results saved to: data/variant_test_results_20251125_103045.csv

Test Summary:
  • Total tests run: 20
  • Successful: 20
  • Errors: 0

Generating AI analysis report...
✓ Report generated: reports/variant_analysis_report_20251125_103045.md

================================================================================
TESTING COMPLETE
================================================================================
```

### 4. Review Results

**CSV Results** (`data/variant_test_results_*.csv`):
- All test responses with metadata
- Response lengths and timestamps
- Import into Excel/Google Sheets for further analysis

**AI Analysis Report** (`reports/variant_analysis_report_*.md`):
- Executive summary with clear recommendation
- Statistical comparison of variants
- Qualitative analysis of tone and style
- Suggestions for improvements

## 🏗️ Project Structure

```
ab-prompt-testing-framework/
├── app/
│   └── lib/
│       ├── services/
│       │   └── gemini.py              # Gemini API client (async)
│       ├── prompts/
│       │   ├── variants/              # Your prompt variants
│       │   │   ├── variant_1.py
│       │   │   ├── variant_2.py
│       │   │   └── variant_N.py
│       │   ├── loader.py              # Dynamic variant loader
│       │   └── analysis_prompt.py     # AI analysis prompt
│       ├── common/                    # Constants, settings, errors
│       ├── variant_tester.py          # Core testing logic
│       └── report_generator.py        # Report generation
│
├── data/                               # Generated CSV results
├── reports/                            # Generated markdown reports
├── tests/                              # Test suite
├── run_tests.py                        # Main test runner script
├── .env                                # Your API key (don't commit!)
├── .env.example                        # Example configuration
├── Makefile                            # Development commands
├── pyproject.toml                      # Dependencies
└── README.md
```

## 🔐 Authentication Options

### Method 1: API Key (Recommended for Local Development)

1. Get API key from [Google AI Studio](https://aistudio.google.com/apikey)
2. Copy `.env.example` to `.env`
3. Add your key: `GEMINI_API_KEY=your_key_here`

**Pros:** Simple, quick setup
**Cons:** API key stored in file

### Method 2: Google Cloud ADC (Recommended for Production)

1. Install [Google Cloud SDK](https://cloud.google.com/sdk/docs/install)
2. Authenticate: `gcloud auth application-default login`
3. Enable Generative AI API in your GCP project
4. Remove or comment out `GEMINI_API_KEY` in `.env`

**Pros:** More secure, no hardcoded credentials, works with service accounts
**Cons:** Requires Google Cloud setup

**Requirements for ADC:**
- Google Cloud project with Generative AI API enabled
- Appropriate IAM permissions (e.g., `roles/aiplatform.user`)
- For production: Use Service Account or Workload Identity

## 🛠️ Tech Stack

- **AI Models:** Google Gemini 2.0 Flash (generation) + 2.0 Pro (analysis)
- **Language:** Python 3.12+
- **Async:** Full async/await support for parallel API calls
- **Package Manager:** uv (fast Python package manager)
- **Code Quality:** Ruff (linting/formatting), Pyright (type checking)

## 🧪 Key Features

### N-Variant Testing
- Test 2, 3, 5, or any number of prompt variants
- No hardcoded limit - add as many variants as you need
- Results clearly show performance across all variants

### Async Architecture
- All Gemini API calls use async/await for better performance
- Parallel test execution for all variants
- Efficient handling of multiple API calls

### Simple Configuration
- Prompts defined in Python files (no database, no JSON)
- Easy version control with Git
- Clear, readable format

### Data Export
- CSV exports with all test data
- Markdown reports with AI analysis
- Easy to share and archive results

### Quality Tools
- `make lint` - Auto-format with Ruff
- `make typecheck` - Type checking with Pyright
- `make test` - Run test suite
- `make all` - Run all quality checks

## 📝 Development

### Available Commands
```bash
# Install dependencies
make install

# Run tests
python run_tests.py

# Format code
make format

# Lint code
make lint

# Type checking
make typecheck

# Run unit tests
make test

# Run all checks (format, lint, typecheck, test)
make all
```

## 🔧 Advanced Usage

### Test Specific Variants

Modify `run_tests.py` to load only specific variants:

```python
from app.lib.prompts.loader import load_specific_variants

# Load only specific variants
prompts = load_specific_variants(
    variants_dir='app/lib/prompts/variants',
    variant_names=['variant_1', 'variant_3']
)
```

### Custom Test Cases

Test multiple scenarios by running the script multiple times with different `TEST_CASE` values, or create a loop in your script:

```python
test_cases = [
    "Customer: 'I need to return a product'",
    "Customer: 'My order hasn't arrived'",
    "Customer: 'How do I track my shipment?'"
]

for test_case in test_cases:
    result = await tester.run_tests_async(
        prompts=prompts,
        test_case=test_case,
        num_tests=5
    )
    # Save with unique filename
    tester.save_results(result, filename=f'test_{i}.csv')
```

### Skip AI Analysis

To save costs, disable AI analysis in `run_tests.py`:

```python
GENERATE_ANALYSIS = False
```

## 📊 Understanding Results

### CSV Results

Each row contains:
- `test_number`: Test iteration (1, 2, 3...)
- `prompt_version`: Variant name (variant_1, variant_2...)
- `prompt`: Full prompt text
- `test_case`: The test scenario
- `response`: Model's generated response
- `response_length`: Character count of response
- `timestamp`: When the test ran

### AI Analysis Report

The Gemini Pro model analyzes all results and provides:

1. **Executive Summary** - Quick recommendation
2. **Statistical Analysis** - Response lengths, consistency
3. **Qualitative Analysis** - Tone, style, structure
4. **Key Differences** - What makes each variant unique
5. **Contextual Analysis** - Which works best for your use case
6. **Recommendations** - Actionable next steps

## 🤝 Contributing

Contributions welcome! Please ensure:
- Tests pass (`make test`)
- Code is formatted (`make format`)
- Type checking passes (`make typecheck`)

## 📄 License

MIT License - See [LICENSE](LICENSE) file for details

## 🙏 Acknowledgments

Built with:
- [Google Gemini](https://ai.google.dev/) - AI models
- [uv](https://github.com/astral-sh/uv) - Fast Python package manager
- [Ruff](https://github.com/astral-sh/ruff) - Python linter and formatter
