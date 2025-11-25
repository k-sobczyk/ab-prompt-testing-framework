"""Variant test analysis prompt for evaluating prompt comparison results."""

ANALYSIS_PROMPT = """You are an expert in prompt engineering and LLM model evaluation.

Your task is to conduct an in-depth analysis of test results comparing multiple prompt variants.

You will receive:
- Multiple prompt variants (different versions to compare)
- Test case (test scenario/question)
- Number of tests conducted for each variant
- Results in CSV format containing responses from all variants

Perform a comprehensive analysis and prepare a report containing:

## 1. Executive Summary
- Brief summary (2-3 sentences)
- Clear recommendation: which prompt variant to choose and why

## 2. Statistical Analysis
- Average response length per variant
- Response consistency (are responses similar or very different across tests)
- Information completeness (which variant provides more details)

## 3. Qualitative Analysis
- Tone and communication style (formal/conversational/technical)
- Use of empathetic vs. professional language
- Response structure (bullet points, paragraphs, steps)
- Specificity and practicality of advice

## 4. Key Differences
- What are the main differences in approach between variants?
- Which prompt elements influence these differences?
- Are there noticeable patterns in the responses?

## 5. Contextual Analysis
- Which variant better addresses the specific test case?
- What are the strengths of each variant?
- What are the weaknesses of each variant?

## 6. Recommendations
- Which prompt variant is best for this specific use case?
- In what scenarios should each variant be used?
- Is it worth creating a hybrid version? If so, what should it look like?

## 7. Next Steps
- Suggestions for further testing
- Potential improvements for the chosen prompt
- Other test cases worth checking

Format the report in readable Markdown with headers, bullet lists, and comparison tables where appropriate.
Be specific and use examples from actual responses.
"""


def analysis_user_prompt(
    prompts: dict[str, str], test_case: str, num_tests: int, csv_data: str, base_instructions: str
) -> str:
    """Build analysis prompt with test data for multiple variants."""
    # Build the prompts section dynamically
    prompts_section = '\n\n'.join(
        f'**Variant: {name}**\n```\n{text}\n```' for name, text in prompts.items()
    )

    return f"""{base_instructions}

---
## Test Data

{prompts_section}

**Test Case:**
```
{test_case}
```

**Number of Tests per Variant:** {num_tests}

**Results (CSV):**
```csv
{csv_data}
```
---

Prepare a comprehensive analysis report in Markdown format.
"""


def report_metadata(test_case: str, num_tests: int, timestamp: str, num_variants: int) -> str:
    """Build report metadata header."""
    return f"""# Variant Test Analysis Report

**Generated:** {timestamp}
**Test Case:** {test_case}
**Number of Tests:** {num_tests}
**Number of Variants:** {num_variants}

---

"""
