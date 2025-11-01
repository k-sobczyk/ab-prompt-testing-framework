# 🧪 AB Prompt Testing Framework

A Streamlit-based framework for A/B testing LLM prompts and automatically generating knowledge base snippets from business documentation. Built with Google Gemini 2.0 Flash and 2.5 Pro.

## 🎯 What It Does

**Two main features:**

1. **Knowledge Base Creator** - Transforms business documentation into structured Q&A snippets for chatbots/LLMs
2. **A/B Testing** - Compares two prompt versions with statistical analysis and AI-powered recommendations

## ⚡ Quick Start

### Prerequisites
- **Option A (Docker):** Docker and Docker Compose
- **Option B (Local):** Python 3.13+ and **uv** package manager
- Google Gemini API key ([Get one here](https://aistudio.google.com/apikey))

### Option A: Run with Docker (Recommended)

```bash
# Clone repository
git clone <your-repo-url>
cd ab-prompt-testing-framework

# Configure API key
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# Run with Docker
docker compose up

# Access the app at http://localhost:8501
```

**Features:**
- ✅ Multi-stage optimized build (~200MB image)
- ✅ Built-in health checks with auto-restart
- ✅ Persistent data storage (`data/` and `reports/` directories)
- ✅ No Python/dependency installation needed

**Docker Commands:**
```bash
docker compose up          # Start the app
docker compose up -d       # Start in background
docker compose down        # Stop the app
docker compose logs -f     # View logs
docker compose ps          # Check health status
```

### Option B: Run Locally (Development)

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

# Configure API key
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# Run the app
make serve
```

The app will automatically open in your browser at `http://localhost:8501`

**Alternative:** Use `make serve-headless` to run without auto-opening browser

## 📖 How to Use

### 1. Knowledge Base Creator
1. Select **"KB Creator"** tab in the app
2. Paste your business documentation
3. (Optional) Customize the system prompt
4. Click **"Generate Knowledge Base Snippets"**
5. Download or copy the generated Q&A snippets

**Example Input:**
```
Our Payment API supports credit cards, PayPal, and bank transfers.
To process a payment, send POST to /api/v1/payments with amount,
currency, and customer_id. Returns 200 with transaction_id on success.
```

**Example Output:**
```
Q: What payment methods does the API support?
A: The API supports credit cards (default), PayPal, and bank transfers.

Q: How do I send a payment request?
A: Send POST to /api/v1/payments with amount, currency, and customer_id.

Q: What does the API return on success?
A: Returns status 200 with transaction_id.
```

### 2. A/B Testing
1. Select **"A/B Testing"** tab
2. Enter **Prompt A** (first version)
3. Enter **Prompt B** (second version)
4. Define your **test case** (question/scenario)
5. Set number of tests (1-50)
6. Click **"Run A/B Tests"**
7. Review results table and AI-generated analysis report

**Example:**
- **Prompt A:** "You are a professional customer support assistant."
- **Prompt B:** "You're a friendly customer support agent!"
- **Test Case:** Customer asks about returning a damaged product
- **Result:** After 20 tests, get statistical comparison + recommendation

## 🏗️ Project Structure

```
ab-prompt-testing-framework/
├── app/
│   ├── lib/
│   │   ├── services/
│   │   │   └── gemini.py           # Gemini API client (async)
│   │   ├── prompts/                # Default prompts (Python modules)
│   │   ├── common/                 # Constants, settings, errors
│   │   ├── kb_generator.py         # KB snippet generator
│   │   ├── ab_tester.py            # A/B testing logic
│   │   └── report_generator.py     # Report generation
│   │
│   └── web/
│       ├── streamlit_app.py        # Main landing page
│       └── pages/
│           ├── 1_kb_creator.py     # KB Creator UI
│           └── 2_ab_testing.py     # A/B Testing UI
│
├── data/                            # Generated CSV results
├── reports/                         # Generated markdown reports
├── tests/                           # Test suite
├── .env                             # Your API key (don't commit!)
├── .env.example                     # Example configuration
├── Makefile                         # Development commands
├── pyproject.toml                   # Dependencies
├── run.py                           # Launch script
└── README.md
```

## 🛠️ Tech Stack

- **Frontend:** Streamlit (Python web UI)
- **AI Models:** Google Gemini 2.0 Flash (generation) + 2.5 Pro (analysis)
- **Language:** Python 3.13+
- **Async:** Full async/await support for API calls
- **Code Quality:** Ruff (linting/formatting), Pyright (type checking)

## 🧪 Key Features

### Async Architecture
- All Gemini API calls use async/await for better performance
- Parallel test execution when possible
- Non-blocking UI during generation

### Customizable Prompts
- Edit system prompts directly in the UI
- Or modify Python modules in `app/lib/prompts/`
- Full control over generation behavior

### Data Export
- **KB Creator:** Saves snippets as .txt files in `data/`
- **A/B Testing:** Exports results as CSV + markdown reports in `reports/`
- Download directly from UI or access files

### Quality Tools
- `make lint` - Auto-format with Ruff
- `make typecheck` - Type checking with Pyright
- `make all` - Run all quality checks

## 📝 Development

### Available Commands
```bash
# Install dependencies
make install

# Run the app (opens browser)
make serve

# Run the app (headless mode)
make serve-headless

# Format code
make format

# Lint code
make lint

# Type checking
make typecheck

# Run tests
make test

# Run all checks (format, lint, typecheck, test)
make all
```

### Environment Variables (.env)
```env
GEMINI_API_KEY=your_api_key_here
```

## 📄 License

MIT License - See [LICENSE](LICENSE) file for details
