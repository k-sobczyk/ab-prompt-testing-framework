"""Prompt Manager - CRUD operations for custom prompts."""

import json
from datetime import datetime
from pathlib import Path

from app.lib.common.constants import CUSTOM_PROMPTS_DIR, MAX_CUSTOM_PROMPTS
from app.lib.common.validators import validate_prompt_content
from app.lib.prompts.ab_analysis_prompt import AB_ANALYSIS_PROMPT
from app.lib.prompts.kb_system_prompt import KB_SYSTEM_PROMPT


class PromptManager:
    """Manages prompt storage, retrieval, and validation."""

    def __init__(self, storage_path: str | None = None):
        """Initialize Prompt Manager.

        Args:
            storage_path: Path to custom prompts JSON file (defaults to CUSTOM_PROMPTS_DIR/custom_prompts.json)
        """
        if storage_path is None:
            storage_dir = Path(CUSTOM_PROMPTS_DIR)
            storage_dir.mkdir(parents=True, exist_ok=True)
            storage_path = str(storage_dir / 'custom_prompts.json')

        self.storage_path = Path(storage_path)
        self.prompts_cache = self._load_prompts()

    def _load_prompts(self) -> dict:
        """Load custom prompts from JSON file."""
        if not self.storage_path.exists():
            return {}

        try:
            with open(self.storage_path, encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_prompts(self) -> None:
        """Save prompts cache to JSON file."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(self.prompts_cache, f, indent=2, ensure_ascii=False)

    def get_default_prompt(self, prompt_type: str) -> str:
        """Get default prompt by type.

        Args:
            prompt_type: Either 'kb' or 'ab_analysis'

        Returns:
            str: Default prompt content
        """
        if prompt_type == 'kb':
            return KB_SYSTEM_PROMPT
        elif prompt_type == 'ab_analysis':
            return AB_ANALYSIS_PROMPT
        else:
            raise ValueError(f"Unknown prompt type: {prompt_type}. Use 'kb' or 'ab_analysis'.")

    def get_active_prompt(self, session_state: dict, prompt_type: str) -> str:
        """Get active prompt from session state or default.

        Args:
            session_state: Streamlit session state
            prompt_type: Either 'kb' or 'ab_analysis'

        Returns:
            str: Active prompt content
        """
        session_key = f'{prompt_type}_system_prompt' if prompt_type == 'kb' else f'{prompt_type}_prompt'

        if session_key in session_state:
            return session_state[session_key]

        return self.get_default_prompt(prompt_type)

    def save_custom_prompt(self, name: str, content: str, category: str, description: str = '') -> None:
        """Save a custom prompt.

        Args:
            name: Unique name for the prompt
            content: Prompt content
            category: 'kb' or 'ab'
            description: Optional description

        Raises:
            ValueError: If max custom prompts exceeded or validation fails
        """
        # Validate content
        errors, _ = validate_prompt_content(content)
        if errors:
            raise ValueError(f'Prompt validation failed: {", ".join(errors)}')

        # Check limits
        if len(self.prompts_cache) >= MAX_CUSTOM_PROMPTS:
            raise ValueError(f'Maximum custom prompts ({MAX_CUSTOM_PROMPTS}) reached. Delete some to add new.')

        # Save prompt
        self.prompts_cache[name] = {
            'content': content,
            'category': category,
            'description': description,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
        }

        self._save_prompts()

    def list_custom_prompts(self, category: str | None = None) -> list[dict]:
        """List custom prompts.

        Args:
            category: Optional filter by category ('kb' or 'ab')

        Returns:
            list: List of prompt dictionaries with name and metadata
        """
        prompts = []

        for name, data in self.prompts_cache.items():
            if category is None or data.get('category') == category:
                prompts.append({'name': name, **data})

        # Sort by updated_at descending
        prompts.sort(key=lambda x: x.get('updated_at', ''), reverse=True)

        return prompts

    def get_custom_prompt(self, name: str) -> dict | None:
        """Get a specific custom prompt by name.

        Args:
            name: Prompt name

        Returns:
            dict: Prompt data or None if not found
        """
        return self.prompts_cache.get(name)

    def delete_custom_prompt(self, name: str) -> bool:
        """Delete a custom prompt.

        Args:
            name: Prompt name to delete

        Returns:
            bool: True if deleted, False if not found
        """
        if name in self.prompts_cache:
            del self.prompts_cache[name]
            self._save_prompts()
            return True

        return False

    def update_custom_prompt(self, name: str, content: str | None = None, description: str | None = None) -> None:
        """Update an existing custom prompt.

        Args:
            name: Prompt name
            content: New content (optional)
            description: New description (optional)

        Raises:
            ValueError: If prompt not found or validation fails
        """
        if name not in self.prompts_cache:
            raise ValueError(f'Prompt "{name}" not found')

        if content is not None:
            errors, _ = validate_prompt_content(content)
            if errors:
                raise ValueError(f'Prompt validation failed: {", ".join(errors)}')
            self.prompts_cache[name]['content'] = content

        if description is not None:
            self.prompts_cache[name]['description'] = description

        self.prompts_cache[name]['updated_at'] = datetime.now().isoformat()
        self._save_prompts()

    def reset_to_default(self, session_state: dict, prompt_type: str) -> str:
        """Reset prompt to default in session state.

        Args:
            session_state: Streamlit session state
            prompt_type: Either 'kb' or 'ab_analysis'

        Returns:
            str: Default prompt content
        """
        default_prompt = self.get_default_prompt(prompt_type)
        session_key = f'{prompt_type}_system_prompt' if prompt_type == 'kb' else f'{prompt_type}_prompt'
        session_state[session_key] = default_prompt

        return default_prompt

    def export_prompts(self) -> str:
        """Export all custom prompts as JSON string.

        Returns:
            str: JSON string of all custom prompts
        """
        return json.dumps(self.prompts_cache, indent=2, ensure_ascii=False)

    def import_prompts(self, json_data: str, merge: bool = True) -> int:
        """Import prompts from JSON string.

        Args:
            json_data: JSON string containing prompts
            merge: If True, merge with existing; if False, replace

        Returns:
            int: Number of prompts imported

        Raises:
            ValueError: If JSON is invalid or exceeds limits
        """
        try:
            imported = json.loads(json_data)
        except json.JSONDecodeError as e:
            raise ValueError(f'Invalid JSON: {str(e)}') from e

        if not isinstance(imported, dict):
            raise ValueError('JSON must be an object/dictionary')

        # Check limits
        new_total = len(imported) if not merge else len(self.prompts_cache) + len(imported)
        if new_total > MAX_CUSTOM_PROMPTS:
            raise ValueError(
                f'Import would exceed maximum prompts ({MAX_CUSTOM_PROMPTS}). '
                f'Current: {len(self.prompts_cache)}, Importing: {len(imported)}'
            )

        # Import
        if not merge:
            self.prompts_cache = imported
        else:
            self.prompts_cache.update(imported)

        self._save_prompts()

        return len(imported)

    def validate_prompt(self, content: str) -> tuple[list[str], list[str]]:
        """Validate prompt content.

        Args:
            content: Prompt content to validate

        Returns:
            tuple: (errors, warnings) - lists of validation messages
        """
        return validate_prompt_content(content)
