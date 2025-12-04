#!/usr/bin/env python3
"""Test script for Gemini model variants.

This script reads test cases from data/model-test.csv and runs API calls
to verify model functionality and result saving.

Initial test: 1 API call per variant (4 total)
Future: Scale to 20 calls per variant using VariantTester framework
"""

import csv
import json
import time
from datetime import datetime
from pathlib import Path

from app.lib.services.gemini import GeminiClient


def load_test_cases(csv_path: str) -> list[dict]:
    """Load test cases from CSV file."""
    test_cases = []

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['model'] and row['scenario']:
                test_cases.append({
                    'model': row['model'].strip(),
                    'scenario': row['scenario'].strip(),
                    'shot_number': row['shot_number'].strip() if row['shot_number'] else '',
                    'system_prompt': row['system prompt'].strip(),
                    'user_prompt': row['user prompt'].strip(),
                })

    return test_cases


def extract_response_text(raw_response: str) -> str:
    """Extract the 'response' field value from JSON output.

    Args:
        raw_response: Raw API response, potentially containing JSON

    Returns:
        Extracted response text, or original text if not valid JSON
    """
    try:
        # Remove markdown code blocks if present (```json ... ```)
        cleaned = raw_response.strip()
        if cleaned.startswith('```'):
            # Find the first newline after opening ```
            start = cleaned.find('\n')
            # Find the closing ```
            end = cleaned.rfind('```')
            if start != -1 and end != -1:
                cleaned = cleaned[start+1:end].strip()

        # Try to parse as JSON
        data = json.loads(cleaned)
        # Extract the 'response' field if it exists
        if isinstance(data, dict) and 'response' in data:
            return data['response']
        # If no 'response' field, return the original
        return raw_response
    except (json.JSONDecodeError, TypeError, ValueError):
        # If not valid JSON, return as-is
        return raw_response


def run_single_test(
    client: GeminiClient,
    model_name: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.7
) -> tuple[str, float]:
    """Run a single API call and measure latency."""
    start_time = time.time()

    try:
        if model_name == 'gemini-2.0-flash':
            raw_response = client.generate_with_flash_2_0(
                prompt=user_prompt,
                system_instruction=system_prompt,
                temperature=temperature
            )
        elif model_name == 'gemini-2.5-flash':
            raw_response = client._generate(
                model_name='gemini-2.5-flash',
                prompt=user_prompt,
                system_instruction=system_prompt,
                temperature=temperature,
                max_tokens=None
            )
        else:
            raise ValueError(f"Unsupported model: {model_name}")

        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000

        # Extract just the response text from JSON
        response_text = extract_response_text(raw_response)
        return response_text, latency_ms

    except Exception as e:
        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000
        return f"ERROR: {str(e)}", latency_ms


def save_results_to_csv(results: list[dict], output_path: str) -> None:
    """Save test results to timestamped CSV file."""
    fieldnames = [
        'model', 'scenario', 'shot_number', 'system_prompt',
        'user_prompt', 'response', 'latency_ms', 'timestamp'
    ]

    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults saved to: {output_path}")


def main():
    """Main execution function."""
    print("=" * 80)
    print("Gemini Model Testing - Initial Validation")
    print("=" * 80)

    CSV_INPUT = 'data/model-test.csv'
    DATA_DIR = Path('data')
    TEMPERATURE = 0.7

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_filename = f'gemini_test_results_{timestamp}.csv'
    output_path = DATA_DIR / output_filename

    print(f"\n[CONFIG]")
    print(f"  Input CSV: {CSV_INPUT}")
    print(f"  Output CSV: {output_path}")
    print(f"  Temperature: {TEMPERATURE}")

    print(f"\n[SETUP]")
    try:
        client = GeminiClient()
        print(f"  ✓ GeminiClient initialized")
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        return

    print(f"\n[LOADING TEST CASES]")
    try:
        test_cases = load_test_cases(CSV_INPUT)
        print(f"  ✓ Loaded {len(test_cases)} test cases")
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        return

    print(f"\n[TEST MATRIX]")
    for i, tc in enumerate(test_cases, 1):
        print(f"  {i}. {tc['model']:20s} | {tc['scenario']:15s}")

    CALLS_PER_VARIANT = 25
    total_tests = len(test_cases) * CALLS_PER_VARIANT

    print(f"\n[RUNNING TESTS]")
    print(f"  Calls per variant: {CALLS_PER_VARIANT}")
    print(f"  Total API calls: {total_tests}")
    results = []
    test_counter = 0

    for variant_idx, test_case in enumerate(test_cases, 1):
        model = test_case['model']
        scenario = test_case['scenario']

        print(f"\n  Variant {variant_idx}/{len(test_cases)}: {model} - {scenario}")

        for call_num in range(1, CALLS_PER_VARIANT + 1):
            test_counter += 1
            print(f"    [{test_counter}/{total_tests}] Call {call_num}/{CALLS_PER_VARIANT}...", end='', flush=True)

            response, latency_ms = run_single_test(
                client=client,
                model_name=model,
                system_prompt=test_case['system_prompt'],
                user_prompt=test_case['user_prompt'],
                temperature=TEMPERATURE
            )

            print(f" {latency_ms:.0f}ms")

            result = {
                'model': model,
                'scenario': scenario,
                'shot_number': test_case['shot_number'],
                'system_prompt': test_case['system_prompt'],
                'user_prompt': test_case['user_prompt'],
                'response': response,
                'latency_ms': f"{latency_ms:.2f}",
                'timestamp': datetime.now().isoformat()
            }

            results.append(result)

        print(f"  ✓ Completed {CALLS_PER_VARIANT} calls for {model} - {scenario}")

    print(f"\n[SAVING RESULTS]")
    try:
        save_results_to_csv(results, str(output_path))
        print(f"  ✓ Saved {len(results)} results")
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        return

    print(f"\n[SUMMARY]")
    print(f"  Total tests: {len(results)}")
    avg_latency = sum(float(r['latency_ms']) for r in results) / len(results)
    print(f"  Average latency: {avg_latency:.2f}ms")
    print(f"  Results file: {output_path}")

    print(f"\n" + "=" * 80)
    print(f"Testing complete!")
    print(f"=" * 80)


if __name__ == '__main__':
    main()
