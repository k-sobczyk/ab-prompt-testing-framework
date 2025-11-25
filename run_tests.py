"""Simple CLI runner for variant prompt testing framework."""

import asyncio
from pathlib import Path

from app.lib.prompts.loader import load_variant_prompts
from app.lib.report_generator import ReportGenerator
from app.lib.services.gemini import GeminiClient
from app.lib.variant_tester import VariantTester

# =============================================================================
# CONFIGURATION - Edit these values to run your tests
# =============================================================================

# Test case / scenario to evaluate
TEST_CASE = """Customer inquiry: "I received my laptop 3 days ago and it arrived with a cracked screen. \
I need this for work urgently. What should I do?"
"""

# Number of test iterations to run for each variant
NUM_TESTS = 10

# Temperature for model generation (0.0 = deterministic, 1.0 = creative)
TEMPERATURE = 0.7

# Variants directory (where your variant_*.py files are located)
VARIANTS_DIR = Path('app/lib/prompts/variants')

# Output directory for results
OUTPUT_DIR = 'data'

# Whether to generate AI analysis report (requires additional API call)
GENERATE_ANALYSIS = True


# =============================================================================
# Main execution
# =============================================================================


def progress_callback(current: int, total: int) -> None:
    """Display progress during test execution."""
    percentage = (current / total) * 100
    print(f'Progress: {current}/{total} ({percentage:.1f}%)')


async def main():
    """Run variant tests and optionally generate analysis report."""
    print('=' * 80)
    print('VARIANT PROMPT TESTING FRAMEWORK')
    print('=' * 80)
    print()

    # Load prompt variants
    print(f'Loading variants from: {VARIANTS_DIR}')
    try:
        prompts = load_variant_prompts(VARIANTS_DIR)
        print(f'✓ Loaded {len(prompts)} variants: {", ".join(prompts.keys())}')
    except Exception as e:
        print(f'✗ Error loading variants: {e}')
        return

    print()

    # Display test configuration
    print('Test Configuration:')
    print(f'  • Test case: {TEST_CASE[:100]}...')
    print(f'  • Number of tests per variant: {NUM_TESTS}')
    print(f'  • Temperature: {TEMPERATURE}')
    print(f'  • Total API calls: {NUM_TESTS * len(prompts)}')
    print()

    # Initialize tester
    print('Initializing Gemini client...')
    client = GeminiClient()
    tester = VariantTester(client=client)
    print('✓ Client initialized')
    print()

    # Run tests
    print('Running tests...')
    print('-' * 80)
    try:
        result = await tester.run_tests_async(
            prompts=prompts,
            test_case=TEST_CASE,
            num_tests=NUM_TESTS,
            temperature=TEMPERATURE,
            progress_callback=progress_callback,
        )
        print('-' * 80)
        print('✓ Tests completed')
    except Exception as e:
        print(f'✗ Error during testing: {e}')
        return

    print()

    # Save results
    print('Saving results...')
    try:
        csv_path = tester.save_results(result, output_dir=OUTPUT_DIR)
        print(f'✓ Results saved to: {csv_path}')
    except Exception as e:
        print(f'✗ Error saving results: {e}')
        return

    # Display summary
    print()
    print('Test Summary:')
    print(f'  • Total tests run: {len(result.results)}')
    print(f'  • Successful: {len(result.results)}')
    print(f'  • Errors: {len(result.errors)}')

    if result.errors:
        print()
        print('Errors:')
        for error in result.errors:
            print(f'  • Test {error["test_number"]}, {error["prompt_version"]}: {error["error"]}')

    # Generate analysis report (optional)
    if GENERATE_ANALYSIS:
        print()
        print('Generating AI analysis report...')
        try:
            report_gen = ReportGenerator(client=client)
            report, report_path = report_gen.generate_and_save(result)
            print(f'✓ Report generated: {report_path}')
        except Exception as e:
            print(f'✗ Error generating report: {e}')

    print()
    print('=' * 80)
    print('TESTING COMPLETE')
    print('=' * 80)


if __name__ == '__main__':
    asyncio.run(main())
