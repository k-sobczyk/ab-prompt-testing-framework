# Quick Start: Test 20 Cases Across Multiple Models & Prompts

## ✅ What You Have

I've already set up everything for you to test **20 customer support scenarios** across **4 combinations** (2 prompts × 2 models):

1. **Gemini 2.0 Flash + Professional Prompt**
2. **Gemini 2.0 Flash + Friendly Prompt**
3. **Gemini 2.5 Flash + Professional Prompt**
4. **Gemini 2.5 Flash + Friendly Prompt**

## 🚀 How to Run

```bash
python run_matrix_tests.py
```

That's it! The script will:
- Test all 20 customer scenarios
- Run each scenario against all 4 combinations
- Measure latency for every API call
- Generate a CSV with all results

## 📊 What You Get

### Total API Calls
```
20 test cases × 4 variants = 80 API calls
```

### CSV Output (`data/matrix_test_results_*.csv`)

Each row contains:
- `case_number` - Which test case (1-20)
- `variant_name` - Which combination (e.g., "flash_2_5_prompt_2")
- `model` - Which model (e.g., "gemini-2.5-flash")
- `test_case` - The customer question
- `response` - Model's answer
- `response_length` - Character count
- **`latency_ms`** - Response time in milliseconds
- `tags` - For filtering (e.g., "flash-2.5, prompt-2")

### Console Output

The script prints real-time progress and statistics:

```
Test Case 1/20: Customer: 'I received my laptop 3 days ago and it arrived with a ...
  ✓ flash_2_0_prompt_1: 1234.5ms
  ✓ flash_2_0_prompt_2: 987.2ms
  ✓ flash_2_5_prompt_1: 856.3ms
  ✓ flash_2_5_prompt_2: 723.1ms

Test Case 2/20: Customer: 'My order was supposed to arrive yesterday but it hasn...
  ✓ flash_2_0_prompt_1: 1198.7ms
  ✓ flash_2_0_prompt_2: 945.8ms
  ...
```

At the end, you get summary statistics:

```
LATENCY ANALYSIS
================================================================================

By Variant:
flash_2_0_prompt_1  | Avg: 1216.3ms | Min: 1034.1ms | Max: 1456.8ms | Tests: 20
flash_2_0_prompt_2  | Avg:  966.5ms | Min:  834.2ms | Max: 1123.4ms | Tests: 20
flash_2_5_prompt_1  | Avg:  845.3ms | Min:  723.1ms | Max:  978.5ms | Tests: 20
flash_2_5_prompt_2  | Avg:  712.3ms | Min:  634.5ms | Max:  823.7ms | Tests: 20

By Model:
gemini-2.0-flash-exp  | Avg: 1091.4ms | Calls: 40
gemini-2.5-flash      | Avg:  778.8ms | Calls: 40

By Prompt Type:
prompt-1 (Professional) | Avg: 1030.8ms | Calls: 40
prompt-2 (Friendly)     | Avg:  839.4ms | Calls: 40
```

## 🎯 Key Questions You Can Answer

### 1. Which model is faster overall?
Look at **"By Model"** section - compare average latency

### 2. Which prompt style is faster?
Look at **"By Prompt Type"** section - compare prompt-1 vs prompt-2

### 3. Which combination is best?
Look at **"By Variant"** section - lowest average latency wins

### 4. Which combination gives best quality?
Open the CSV and read the actual responses for each variant

### 5. Is performance consistent across test cases?
Look at min/max range for each variant

## 🔧 Customization

### Change Test Cases

Edit lines 20-41 in [run_matrix_tests.py](run_matrix_tests.py:20-41):

```python
TEST_CASES = [
    "Your custom test case 1",
    "Your custom test case 2",
    # ... add more
]
```

### Run Multiple Iterations Per Case

For statistical reliability, increase iterations (line 44):

```python
NUM_ITERATIONS_PER_CASE = 3  # Run each test case 3 times
```

This would give you: `20 cases × 4 variants × 3 iterations = 240 API calls`

### Change Temperature

Adjust creativity (line 47):

```python
TEMPERATURE = 0.7  # 0.0 = deterministic, 1.0 = creative
```

### Test Different Models

Create new variant files in `app/lib/prompts/variants/`:

```python
# app/lib/prompts/variants/pro_prompt_1.py
MODEL = 'gemini-2.5-pro-latest'  # Use Pro model
PROMPT = """Your prompt here"""
```

## 📈 Example Analysis

After running, you might discover:

```
✅ Gemini 2.5 Flash is 28% faster than 2.0 Flash
✅ Friendly prompt (prompt-2) is 19% faster than Professional (prompt-1)
✅ Best combination: flash_2_5_prompt_2 (712ms avg)
✅ Professional prompts give longer responses (456 chars vs 298 chars)
```

**Decision:** Use Gemini 2.5 Flash + Friendly Prompt for:
- Faster responses
- More concise answers
- Lower latency = better UX

## 💰 Cost Estimate

Gemini 2.5 Flash pricing (as of Dec 2024):
- Input: $0.075 per 1M tokens
- Output: $0.30 per 1M tokens

For 80 API calls with ~100 tokens input + ~200 tokens output each:
- Approximate cost: **$0.001 - $0.01** (very cheap!)

## ⚡ Pro Tips

1. **Start small** - Test with 3-5 cases first to verify everything works
2. **Monitor progress** - Watch the console output to catch issues early
3. **Check CSV immediately** - Make sure responses look good before running full suite
4. **Compare systematically** - Focus on one dimension at a time (model, then prompt, then combination)
5. **Consider context** - Some prompts might be faster but lower quality

## 🐛 Troubleshooting

**Error: "Variants directory not found"**
- Make sure you're in the project root directory

**Error: "API key not found"**
- Check your `.env` file has `GEMINI_API_KEY=your_key_here`

**Error: "Rate limit exceeded"**
- Reduce `NUM_ITERATIONS_PER_CASE` or add delays between test cases

**Slow performance**
- This is normal! Each API call takes ~700-1200ms
- 80 calls will take ~2-3 minutes total (they run in parallel per test case)

## 🎉 You're Ready!

Just run:
```bash
python run_matrix_tests.py
```

And watch the magic happen! 🚀
