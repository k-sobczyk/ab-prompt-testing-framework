"""Matrix test runner for testing prompt × model combinations with latency tracking."""

import asyncio
import time
from pathlib import Path

import google.generativeai as genai
import pandas as pd

from app.lib.common.settings import Settings
from app.lib.prompts.loader import load_variant_configs
from app.lib.report_generator import ReportGenerator
from app.lib.services.gemini import GeminiClient

# =============================================================================
# CONFIGURATION - Edit these values to run your tests
# =============================================================================

# Multiple test cases to evaluate
TEST_CASES = [
    "Customer: 'I received my laptop 3 days ago and it arrived with a cracked screen. I need this for work urgently. What should I do?'",
    "Customer: 'My order was supposed to arrive yesterday but it hasn't shown up yet. Can you help me track it?'",
    "Customer: 'I want to return a pair of shoes I bought last week. What's your return policy?'",
    "Customer: 'The product I received is different from what I ordered. How do I get a replacement?'",
    "Customer: 'I was charged twice for my order. Can you help me get a refund?'",
    "Customer: 'How long does shipping usually take? I need the item by next Friday.'",
    "Customer: 'Can I change my shipping address? My order hasn't shipped yet.'",
    "Customer: 'I received an empty box. Where is my product?'",
    "Customer: 'The product stopped working after 2 days. Is it covered by warranty?'",
    "Customer: 'I need to cancel my order. It was placed 10 minutes ago.'",
    "Customer: 'How do I apply a discount code to my order?'",
    "Customer: 'I haven't received a confirmation email for my order. Did it go through?'",
    "Customer: 'The item I want is out of stock. When will it be available again?'",
    "Customer: 'I need a receipt for my purchase for tax purposes. How can I get one?'",
    "Customer: 'Can I exchange this item for a different size?'",
    "Customer: 'My package says it was delivered but I never received it. What should I do?'",
    "Customer: 'Is there a way to expedite my shipping? I need it urgently.'",
    "Customer: 'I was sent the wrong color. Can I get the correct one without paying for return shipping?'",
    "Customer: 'Do you offer price matching? I found the same item cheaper elsewhere.'",
    "Customer: 'I'm having trouble using a gift card on your website. Can you help?'",
]

# Number of test iterations per test case (for measuring consistency and latency variance)
NUM_ITERATIONS_PER_CASE = 1  # Set to 1 to run each test case once, or higher for statistical analysis

# Temperature for model generation (0.0 = deterministic, 1.0 = creative)
TEMPERATURE = 0.7

# Variants directory (where your variant_*.py files are located)
VARIANTS_DIR = Path('app/lib/prompts/variants')

# Output directory for results
OUTPUT_DIR = 'data'

# Whether to generate AI analysis report (requires additional API call)
GENERATE_ANALYSIS = False  # Set to False for large test runs


# =============================================================================
# Enhanced functions with latency tracking and model support
# =============================================================================


async def run_single_test_with_latency(
    prompt: str, test_case: str, model_name: str, temperature: float, client: GeminiClient
) -> tuple[str, str | None, float]:
    """
    Run single test with latency measurement.

    Returns: (response, error, latency_ms)
    """
    start_time = time.perf_counter()

    try:
        # Create a model instance for the specific model
        model = genai.GenerativeModel(model_name)

        # Generate response
        response = await model.generate_content_async(
            contents=test_case,
            generation_config=genai.GenerationConfig(
                temperature=temperature,
                max_output_tokens=2048,
            ),
            system_instruction=prompt,
        )

        end_time = time.perf_counter()
        latency_ms = (end_time - start_time) * 1000  # Convert to milliseconds

        return response.text, None, latency_ms

    except Exception as e:
        end_time = time.perf_counter()
        latency_ms = (end_time - start_time) * 1000
        return '', str(e), latency_ms


async def run_matrix_tests(
    variant_configs: dict[str, dict],
    test_cases: list[str],
    num_iterations: int,
    temperature: float,
    client: GeminiClient,
) -> dict:
    """
    Run tests for all variant configurations across multiple test cases with latency tracking.

    Returns results dictionary with all test data including latencies.
    """
    results = []
    errors = []

    total_variants = len(variant_configs)
    total_test_cases = len(test_cases)
    total_calls = total_test_cases * total_variants * num_iterations

    print(
        f'Running {total_test_cases} test cases × {total_variants} variants × {num_iterations} iterations = {total_calls} total API calls'
    )
    print()

    test_number = 0

    for case_idx, test_case in enumerate(test_cases, 1):
        print(f'Test Case {case_idx}/{total_test_cases}: {test_case[:80]}...')

        for iteration in range(1, num_iterations + 1):
            if num_iterations > 1:
                print(f'  Iteration {iteration}/{num_iterations}:')

            # Create tasks for all variants
            tasks = []
            variant_names = []

            for variant_name, config in variant_configs.items():
                prompt = config['prompt']
                model = config['model']

                # Use default model if not specified
                if not model:
                    model = 'gemini-2.0-flash-exp'

                task = run_single_test_with_latency(
                    prompt=prompt, test_case=test_case, model_name=model, temperature=temperature, client=client
                )
                tasks.append(task)
                variant_names.append(variant_name)

            # Run all variants in parallel
            responses = await asyncio.gather(*tasks)

            # Process results
            test_number += 1
            for idx, (variant_name, config) in enumerate(variant_configs.items()):
                response, error, latency_ms = responses[idx]

                if error is None:
                    result_dict = {
                        'test_number': test_number,
                        'case_number': case_idx,
                        'iteration': iteration,
                        'variant_name': variant_name,
                        'prompt': config['prompt'],
                        'model': config['model'] or 'gemini-2.0-flash-exp',
                        'test_case': test_case,
                        'response': response,
                        'response_length': len(response),
                        'latency_ms': round(latency_ms, 2),
                        'description': config['description'],
                        'tags': ','.join(config['tags']),
                    }
                    results.append(result_dict)
                    if num_iterations > 1:
                        print(f'    ✓ {variant_name}: {latency_ms:.1f}ms')
                    else:
                        print(f'  ✓ {variant_name}: {latency_ms:.1f}ms')
                else:
                    error_dict = {
                        'test_number': test_number,
                        'case_number': case_idx,
                        'variant_name': variant_name,
                        'error': error,
                    }
                    errors.append(error_dict)
                    if num_iterations > 1:
                        print(f'    ✗ {variant_name}: ERROR - {error}')
                    else:
                        print(f'  ✗ {variant_name}: ERROR - {error}')

        print()

    return {'results': results, 'errors': errors, 'variant_configs': variant_configs}


def save_results_with_latency(data: dict, output_dir: str = OUTPUT_DIR) -> str:
    """Save test results to CSV including latency metrics."""
    from datetime import datetime

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'matrix_test_results_{timestamp}.csv'
    file_path = output_path / filename

    # Convert to DataFrame and save
    df = pd.DataFrame(data['results'])
    df.to_csv(str(file_path), index=False, encoding='utf-8')

    # Save errors if any
    if data['errors']:
        error_filename = f'matrix_test_errors_{timestamp}.csv'
        error_file_path = output_path / error_filename
        errors_df = pd.DataFrame(data['errors'])
        errors_df.to_csv(str(error_file_path), index=False, encoding='utf-8')

    return str(file_path)


def print_latency_summary(data: dict):
    """Print summary statistics for latency by model and prompt."""
    df = pd.DataFrame(data['results'])

    print()
    print('=' * 80)
    print('LATENCY ANALYSIS')
    print('=' * 80)
    print()

    # Group by variant
    print('By Variant:')
    print('-' * 80)
    variant_stats = df.groupby('variant_name')['latency_ms'].agg(['mean', 'min', 'max', 'std', 'count'])
    for variant_name, row in variant_stats.iterrows():
        print(
            f'{variant_name:30s} | Avg: {row["mean"]:6.1f}ms | Min: {row["min"]:6.1f}ms | Max: {row["max"]:6.1f}ms | Tests: {int(row["count"])}'
        )
    print()

    # Group by model
    print('By Model:')
    print('-' * 80)
    model_stats = df.groupby('model')['latency_ms'].agg(['mean', 'min', 'max', 'count'])
    for model, row in model_stats.iterrows():
        print(
            f'{model:30s} | Avg: {row["mean"]:6.1f}ms | Min: {row["min"]:6.1f}ms | Max: {row["max"]:6.1f}ms | Calls: {int(row["count"])}'
        )
    print()

    # Group by prompt type (extract from tags)
    if 'tags' in df.columns:
        df['prompt_type'] = df['tags'].apply(lambda x: 'prompt-1' if 'prompt-1' in x else 'prompt-2')
        print('By Prompt Type:')
        print('-' * 80)
        prompt_stats = df.groupby('prompt_type')['latency_ms'].agg(['mean', 'min', 'max', 'count'])
        for prompt_type, row in prompt_stats.iterrows():
            print(
                f'{prompt_type:30s} | Avg: {row["mean"]:6.1f}ms | Min: {row["min"]:6.1f}ms | Max: {row["max"]:6.1f}ms | Calls: {int(row["count"])}'
            )
        print()

    # Response length analysis
    print('Response Length by Variant:')
    print('-' * 80)
    length_stats = df.groupby('variant_name')['response_length'].agg(['mean', 'min', 'max'])
    for variant_name, row in length_stats.iterrows():
        print(
            f'{variant_name:30s} | Avg: {row["mean"]:6.0f} chars | Min: {row["min"]:4.0f} | Max: {row["max"]:4.0f}'
        )
    print()

    # Test case coverage
    print('Test Case Coverage:')
    print('-' * 80)
    case_stats = df.groupby('case_number').size()
    print(
        f'Total test cases: {len(case_stats)} | Variants per case: {len(df["variant_name"].unique())} | Total tests: {len(df)}'
    )
    print()


# =============================================================================
# Main execution
# =============================================================================


async def main():
    """Run matrix tests with latency tracking and generate analysis."""
    print('=' * 80)
    print('MATRIX PROMPT × MODEL TESTING FRAMEWORK')
    print('=' * 80)
    print()

    # Load variant configurations
    print(f'Loading variant configurations from: {VARIANTS_DIR}')
    try:
        variant_configs = load_variant_configs(VARIANTS_DIR)
        print(f'✓ Loaded {len(variant_configs)} variants:')
        for name, config in variant_configs.items():
            model = config['model'] or 'default'
            print(f'  • {name:30s} [{model}] - {config["description"]}')
    except Exception as e:
        print(f'✗ Error loading variants: {e}')
        return

    print()

    # Display test configuration
    print('Test Configuration:')
    print(f'  • Number of test cases: {len(TEST_CASES)}')
    print(f'  • Number of variants: {len(variant_configs)}')
    print(f'  • Iterations per case: {NUM_ITERATIONS_PER_CASE}')
    print(f'  • Temperature: {TEMPERATURE}')
    print(f'  • Total API calls: {len(TEST_CASES) * len(variant_configs) * NUM_ITERATIONS_PER_CASE}')
    print()

    # Initialize client
    print('Initializing Gemini client...')
    client = GeminiClient()
    print('✓ Client initialized')
    print()

    # Run tests
    print('Running matrix tests...')
    print('=' * 80)
    try:
        data = await run_matrix_tests(
            variant_configs=variant_configs,
            test_cases=TEST_CASES,
            num_iterations=NUM_ITERATIONS_PER_CASE,
            temperature=TEMPERATURE,
            client=client,
        )
        print('✓ Tests completed')
    except Exception as e:
        print(f'✗ Error during testing: {e}')
        import traceback

        traceback.print_exc()
        return

    # Save results
    print('Saving results...')
    try:
        csv_path = save_results_with_latency(data, output_dir=OUTPUT_DIR)
        print(f'✓ Results saved to: {csv_path}')
    except Exception as e:
        print(f'✗ Error saving results: {e}')
        return

    # Display summary
    num_results = len(data['results'])
    num_errors = len(data['errors'])
    print()
    print('Test Summary:')
    print(f'  • Total tests run: {num_results}')
    print(f'  • Successful: {num_results}')
    print(f'  • Errors: {num_errors}')

    if data['errors']:
        print()
        print('Errors:')
        for error in data['errors']:
            print(f'  • Case {error["case_number"]}, {error["variant_name"]}: {error["error"]}')

    # Print latency analysis
    if num_results > 0:
        print_latency_summary(data)

    print()
    print('=' * 80)
    print('TESTING COMPLETE')
    print('=' * 80)
    print()
    print(f'Results saved to: {csv_path}')
    print()
    print('You can now analyze the results to compare:')
    print('  1. Prompt 1 vs Prompt 2 (across all test cases and models)')
    print('  2. Gemini 2.0 Flash vs Gemini 2.5 Flash (across all test cases and prompts)')
    print('  3. All 4 combinations in the matrix across 20 test cases')
    print('  4. Performance consistency across different types of customer inquiries')


if __name__ == '__main__':
    asyncio.run(main())
