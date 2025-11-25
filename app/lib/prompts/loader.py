"""Loader for dynamically importing prompt variants from Python files."""

import importlib.util
from pathlib import Path


def load_variant_prompts(variants_dir: Path | str) -> dict[str, str]:
    """
    Load all variant prompts from .py files in the specified directory.

    Each variant file should define a PROMPT variable containing the prompt text.

    Args:
        variants_dir: Path to directory containing variant_*.py files

    Returns:
        Dictionary mapping variant names to prompt texts
        Example: {"variant_1": "prompt text...", "variant_2": "prompt text..."}
    """
    variants_path = Path(variants_dir)

    if not variants_path.exists():
        raise FileNotFoundError(f'Variants directory not found: {variants_path}')

    prompts = {}

    for file in sorted(variants_path.glob('*.py')):
        if file.name.startswith('__'):
            continue

        variant_name = file.stem

        # Dynamically import the module
        spec = importlib.util.spec_from_file_location(variant_name, file)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Extract PROMPT variable
            if hasattr(module, 'PROMPT'):
                prompts[variant_name] = module.PROMPT
            else:
                raise AttributeError(f'File {file.name} does not define a PROMPT variable')

    if not prompts:
        raise ValueError(f'No variant files found in {variants_path}')

    return prompts


def load_variant_configs(variants_dir: Path | str) -> dict[str, dict]:
    """
    Load all variant configurations including prompts, models, and metadata.

    Each variant file can define:
    - PROMPT (required): The prompt text
    - MODEL (optional): The model to use (e.g., "gemini-2.0-flash-exp", "gemini-2.5-flash")
    - DESCRIPTION (optional): Human-readable description
    - TAGS (optional): List of tags

    Args:
        variants_dir: Path to directory containing variant_*.py files

    Returns:
        Dictionary mapping variant names to configuration dicts
        Example: {
            "flash_2_0_prompt_1": {
                "prompt": "...",
                "model": "gemini-2.0-flash-exp",
                "description": "...",
                "tags": [...]
            }
        }
    """
    variants_path = Path(variants_dir)

    if not variants_path.exists():
        raise FileNotFoundError(f'Variants directory not found: {variants_path}')

    configs = {}

    for file in sorted(variants_path.glob('*.py')):
        if file.name.startswith('__'):
            continue

        variant_name = file.stem

        # Dynamically import the module
        spec = importlib.util.spec_from_file_location(variant_name, file)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Extract configuration
            if not hasattr(module, 'PROMPT'):
                raise AttributeError(f'File {file.name} does not define a PROMPT variable')

            config = {
                'prompt': module.PROMPT,
                'model': getattr(module, 'MODEL', None),
                'description': getattr(module, 'DESCRIPTION', ''),
                'tags': getattr(module, 'TAGS', []),
            }

            configs[variant_name] = config

    if not configs:
        raise ValueError(f'No variant files found in {variants_path}')

    return configs


def load_specific_variants(variants_dir: Path | str, variant_names: list[str]) -> dict[str, str]:
    """
    Load specific prompt variants by name.

    Args:
        variants_dir: Path to directory containing variant files
        variant_names: List of variant names to load (e.g., ["variant_1", "variant_3"])

    Returns:
        Dictionary mapping variant names to prompt texts
    """
    variants_path = Path(variants_dir)
    prompts = {}

    for variant_name in variant_names:
        file_path = variants_path / f'{variant_name}.py'

        if not file_path.exists():
            raise FileNotFoundError(f'Variant file not found: {file_path}')

        # Dynamically import the module
        spec = importlib.util.spec_from_file_location(variant_name, file_path)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            if hasattr(module, 'PROMPT'):
                prompts[variant_name] = module.PROMPT
            else:
                raise AttributeError(f'File {file_path.name} does not define a PROMPT variable')

    return prompts
