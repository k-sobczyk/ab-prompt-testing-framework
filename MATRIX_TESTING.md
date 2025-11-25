# Matrix Testing: Prompt × Model Comparison

This guide explains how to test multiple prompts across multiple models and measure their performance including latency.

## What is Matrix Testing?

Matrix testing allows you to compare:
- **Different prompts** (e.g., Professional vs Friendly tone)
- **Different models** (e.g., Gemini 2.0 Flash vs Gemini 2.5 Flash)
- **All combinations** in a single test run

Example 2×2 matrix:
```
                  Gemini 2.0 Flash    Gemini 2.5 Flash
Prompt 1 (Pro)    Test Results        Test Results
Prompt 2 (Friend) Test Results        Test Results
```

## Setup

### 1. Create Variant Files with Model Specification

Each variant file specifies both the prompt AND the model to use:

**`app/lib/prompts/variants/flash_2_0_prompt_1.py`:**
```python
"""Gemini 2.0 Flash with Prompt 1: Professional tone."""

MODEL = 'gemini-2.0-flash-exp'  # Specify which model to use

PROMPT = """You are a professional customer support assistant.
Provide clear, formal responses with step-by-step guidance."""

DESCRIPTION = 'Professional tone on Gemini 2.0 Flash'
TAGS = ['flash-2.0', 'prompt-1', 'professional']
```

**`app/lib/prompts/variants/flash_2_5_prompt_1.py`:**
```python
"""Gemini 2.5 Flash with Prompt 1: Professional tone."""

MODEL = 'gemini-2.5-flash'  # Different model, same prompt

PROMPT = """You are a professional customer support assistant.
Provide clear, formal responses with step-by-step guidance."""

DESCRIPTION = 'Professional tone on Gemini 2.5 Flash'
TAGS = ['flash-2.5', 'prompt-1', 'professional']
```

### 2. Configure Test Parameters

Edit [run_matrix_tests.py](run_matrix_tests.py:1-306) at the top:

```python
# Test case
TEST_CASE = """Customer: "I received a damaged laptop. What should I do?" """

# Number of tests per variant
NUM_TESTS = 5

# Temperature
TEMPERATURE = 0.7

# Variants directory
VARIANTS_DIR = Path('app/lib/prompts/variants')
```

### 3. Run Matrix Tests

```bash
python run_matrix_tests.py
```

## Sample Output

```
================================================================================
MATRIX PROMPT × MODEL TESTING FRAMEWORK
================================================================================

Loading variant configurations from: app/lib/prompts/variants
✓ Loaded 4 variants:
  • flash_2_0_prompt_1               [gemini-2.0-flash-exp] - Professional tone on Gemini 2.0 Flash
  • flash_2_0_prompt_2               [gemini-2.0-flash-exp] - Friendly tone on Gemini 2.0 Flash
  • flash_2_5_prompt_1               [gemini-2.5-flash] - Professional tone on Gemini 2.5 Flash
  • flash_2_5_prompt_2               [gemini-2.5-flash] - Friendly tone on Gemini 2.5 Flash

Test Configuration:
  • Test case: Customer inquiry: "I received my laptop 3 days ago...
  • Number of tests per variant: 5
  • Temperature: 0.7
  • Total API calls: 20

Running matrix tests...
================================================================================
Running 5 tests across 4 variants = 20 total API calls

Test iteration 1/5:
  ✓ flash_2_0_prompt_1: 1234.5ms
  ✓ flash_2_0_prompt_2: 987.2ms
  ✓ flash_2_5_prompt_1: 856.3ms
  ✓ flash_2_5_prompt_2: 723.1ms

Test iteration 2/5:
  ✓ flash_2_0_prompt_1: 1198.7ms
  ✓ flash_2_0_prompt_2: 945.8ms
  ✓ flash_2_5_prompt_1: 834.2ms
  ✓ flash_2_5_prompt_2: 701.5ms

...

✓ Tests completed

Saving results...
✓ Results saved to: data/matrix_test_results_20251125_105030.csv

Test Summary:
  • Total tests run: 20
  • Successful: 20
  • Errors: 0

================================================================================
LATENCY ANALYSIS
================================================================================

By Variant:
--------------------------------------------------------------------------------
flash_2_0_prompt_1             | Avg: 1216.3ms | Min: 1198.7ms | Max: 1234.5ms
flash_2_0_prompt_2             | Avg:  966.5ms | Min:  945.8ms | Max:  987.2ms
flash_2_5_prompt_1             | Avg:  845.3ms | Min:  834.2ms | Max:  856.3ms
flash_2_5_prompt_2             | Avg:  712.3ms | Min:  701.5ms | Max:  723.1ms

By Model:
--------------------------------------------------------------------------------
gemini-2.0-flash-exp           | Avg: 1091.4ms | Min:  945.8ms | Max: 1234.5ms | Calls: 10
gemini-2.5-flash               | Avg:  778.8ms | Min:  701.5ms | Max:  856.3ms | Calls: 10

By Prompt Type:
--------------------------------------------------------------------------------
prompt-1                       | Avg: 1030.8ms | Min:  834.2ms | Max: 1234.5ms | Calls: 10
prompt-2                       | Avg:  839.4ms | Min:  701.5ms | Max:  987.2ms | Calls: 10

Response Length by Variant:
--------------------------------------------------------------------------------
flash_2_0_prompt_1             | Avg:    456 chars | Min:  420 | Max:  489
flash_2_0_prompt_2             | Avg:    312 chars | Min:  298 | Max:  334
flash_2_5_prompt_1             | Avg:    468 chars | Min:  445 | Max:  501
flash_2_5_prompt_2             | Avg:    298 chars | Min:  287 | Max:  315

================================================================================
TESTING COMPLETE
================================================================================

You can now analyze the results to compare:
  1. Prompt 1 vs Prompt 2 (across both models)
  2. Gemini 2.0 Flash vs Gemini 2.5 Flash (across both prompts)
  3. All 4 combinations in the matrix
```

## Understanding the Results

### CSV Output

The CSV file ([data/matrix_test_results_*.csv](data/)) contains:

| Column | Description |
|--------|-------------|
| `test_number` | Test iteration (1, 2, 3...) |
| `variant_name` | Name of the variant (e.g., "flash_2_0_prompt_1") |
| `prompt` | Full prompt text |
| `model` | Model used (e.g., "gemini-2.0-flash-exp") |
| `test_case` | The test scenario |
| `response` | Model's generated response |
| `response_length` | Character count of response |
| **`latency_ms`** | **API call latency in milliseconds** |
| `description` | Variant description |
| `tags` | Comma-separated tags |

### Latency Metrics

The script automatically calculates:

1. **By Variant** - Compare each combination (e.g., "Which is fastest: 2.0+Prompt1 or 2.5+Prompt2?")
2. **By Model** - Compare models across all prompts (e.g., "Is 2.5 Flash faster than 2.0 Flash?")
3. **By Prompt** - Compare prompts across all models (e.g., "Does Prompt 1 take longer than Prompt 2?")

### Key Insights You Can Extract

#### 1. Best Prompt Comparison
- Which prompt style (Professional vs Friendly) generates better responses?
- Which prompt is more concise?
- Which prompt users prefer (based on quality analysis)?

#### 2. Best Model Comparison
- Which model is faster?
- Which model gives better quality responses?
- Which model is more cost-effective?

#### 3. Best Combination
- What's the optimal model+prompt pairing?
- Trade-offs between quality, latency, and cost

## Example Analysis Questions

### Question 1: "Which model is faster?"
**Answer from output:**
```
By Model:
gemini-2.0-flash-exp  | Avg: 1091.4ms
gemini-2.5-flash      | Avg:  778.8ms
```
✅ **Gemini 2.5 Flash is ~28% faster**

### Question 2: "Does prompt style affect latency?"
**Answer from output:**
```
By Prompt Type:
prompt-1 (Professional) | Avg: 1030.8ms
prompt-2 (Friendly)     | Avg:  839.4ms
```
✅ **Friendly prompt is faster (likely because responses are shorter)**

### Question 3: "What's the optimal combination?"
**Answer from output:**
```
flash_2_5_prompt_2 | Avg: 712.3ms | Avg: 298 chars
```
✅ **Gemini 2.5 Flash + Friendly Prompt = fastest and most concise**

## Advanced: Testing More Models

You can test additional models by creating more variant files:

```python
# app/lib/prompts/variants/pro_prompt_1.py
MODEL = 'gemini-2.5-pro-latest'
PROMPT = """..."""

# app/lib/prompts/variants/flash_1_5_prompt_1.py
MODEL = 'gemini-1.5-flash-latest'
PROMPT = """..."""
```

Then run the same test script - it will automatically test all combinations!

## Tips

1. **Start with fewer iterations** (`NUM_TESTS = 3`) to test quickly
2. **Increase iterations** (`NUM_TESTS = 10-20`) for production comparisons
3. **Use meaningful variant names** that indicate both model and prompt
4. **Tag your variants** for easier filtering and analysis
5. **Test multiple scenarios** by changing `TEST_CASE` and running multiple times

## Cost Considerations

- Each test iteration calls ALL variants in parallel
- Example: 4 variants × 10 tests = 40 API calls
- Gemini 2.5 Flash is faster AND cheaper than 2.0
- Consider using fewer tests during development

## Next Steps

1. Create your variant files (prompt + model combinations)
2. Configure `run_matrix_tests.py`
3. Run: `python run_matrix_tests.py`
4. Analyze the CSV results
5. Choose the best model+prompt combination for your use case!
