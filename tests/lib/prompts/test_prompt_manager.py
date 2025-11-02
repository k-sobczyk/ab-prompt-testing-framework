"""Unit tests for prompt management module."""

import json
from pathlib import Path

import pytest

from app.lib.common.constants import MAX_CUSTOM_PROMPTS
from app.lib.prompts.ab_analysis_prompt import AB_ANALYSIS_PROMPT
from app.lib.prompts.kb_system_prompt import KB_SYSTEM_PROMPT
from app.lib.prompts.prompt_manager import PromptManager


class TestPromptManager:
    """Test suite for PromptManager class."""

    def test_init_default_storage_path(self, tmp_path, monkeypatch):
        """Test PromptManager initialization with default storage path."""
        # Mock CUSTOM_PROMPTS_DIR to use tmp_path
        monkeypatch.setattr('app.lib.prompts.prompt_manager.CUSTOM_PROMPTS_DIR', str(tmp_path / 'prompts'))

        manager = PromptManager()

        # Parent directory should be created
        assert manager.storage_path.parent.exists()
        assert manager.storage_path.parent.name == 'prompts'
        assert manager.prompts_cache == {}

    def test_init_custom_storage_path(self, tmp_path):
        """Test PromptManager initialization with custom storage path."""
        storage_file = tmp_path / 'custom_prompts.json'

        manager = PromptManager(storage_path=str(storage_file))

        assert manager.storage_path == storage_file
        assert manager.prompts_cache == {}

    def test_load_prompts_nonexistent_file(self, tmp_path):
        """Test loading prompts from nonexistent file returns empty dict."""
        storage_file = tmp_path / 'nonexistent.json'
        manager = PromptManager(storage_path=str(storage_file))

        assert manager.prompts_cache == {}

    def test_load_prompts_existing_file(self, tmp_path):
        """Test loading prompts from existing JSON file."""
        storage_file = tmp_path / 'prompts.json'
        test_data = {'prompt1': {'content': 'Test content', 'category': 'kb'}}

        with open(storage_file, 'w', encoding='utf-8') as f:
            json.dump(test_data, f)

        manager = PromptManager(storage_path=str(storage_file))

        assert manager.prompts_cache == test_data

    def test_load_prompts_invalid_json(self, tmp_path):
        """Test loading prompts handles invalid JSON gracefully."""
        storage_file = tmp_path / 'invalid.json'

        with open(storage_file, 'w', encoding='utf-8') as f:
            f.write('{ invalid json }')

        manager = PromptManager(storage_path=str(storage_file))

        assert manager.prompts_cache == {}

    def test_save_prompts(self, tmp_path):
        """Test saving prompts to JSON file."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        manager.prompts_cache = {'test_prompt': {'content': 'Test content', 'category': 'kb'}}
        manager._save_prompts()

        assert storage_file.exists()

        with open(storage_file, encoding='utf-8') as f:
            loaded_data = json.load(f)

        assert loaded_data == manager.prompts_cache

    def test_get_default_prompt_kb(self):
        """Test getting default KB prompt."""
        manager = PromptManager(storage_path=str(Path('/tmp/test.json')))

        prompt = manager.get_default_prompt('kb')

        assert prompt == KB_SYSTEM_PROMPT

    def test_get_default_prompt_ab_analysis(self):
        """Test getting default A/B analysis prompt."""
        manager = PromptManager(storage_path=str(Path('/tmp/test.json')))

        prompt = manager.get_default_prompt('ab_analysis')

        assert prompt == AB_ANALYSIS_PROMPT

    def test_get_default_prompt_invalid_type(self):
        """Test getting default prompt with invalid type raises error."""
        manager = PromptManager(storage_path=str(Path('/tmp/test.json')))

        with pytest.raises(ValueError, match='Unknown prompt type'):
            manager.get_default_prompt('invalid_type')

    def test_get_active_prompt_from_session_state(self):
        """Test getting active prompt from session state."""
        manager = PromptManager(storage_path=str(Path('/tmp/test.json')))
        session_state = {'kb_system_prompt': 'Custom KB prompt from session'}

        prompt = manager.get_active_prompt(session_state, 'kb')

        assert prompt == 'Custom KB prompt from session'

    def test_get_active_prompt_default_when_not_in_session(self):
        """Test getting active prompt returns default when not in session state."""
        manager = PromptManager(storage_path=str(Path('/tmp/test.json')))
        session_state = {}

        prompt = manager.get_active_prompt(session_state, 'kb')

        assert prompt == KB_SYSTEM_PROMPT

    def test_save_custom_prompt_success(self, tmp_path):
        """Test saving a custom prompt successfully."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        manager.save_custom_prompt(
            name='my_prompt', content='This is a custom prompt for testing', category='kb', description='Test prompt'
        )

        assert 'my_prompt' in manager.prompts_cache
        assert manager.prompts_cache['my_prompt']['content'] == 'This is a custom prompt for testing'
        assert manager.prompts_cache['my_prompt']['category'] == 'kb'
        assert manager.prompts_cache['my_prompt']['description'] == 'Test prompt'
        assert 'created_at' in manager.prompts_cache['my_prompt']
        assert 'updated_at' in manager.prompts_cache['my_prompt']

        # Verify saved to file
        assert storage_file.exists()

    def test_save_custom_prompt_validation_error(self, tmp_path):
        """Test saving custom prompt with invalid content raises error."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        with pytest.raises(ValueError, match='Prompt validation failed'):
            manager.save_custom_prompt(name='invalid', content='', category='kb')

    def test_save_custom_prompt_exceeds_limit(self, tmp_path):
        """Test saving custom prompt when limit reached raises error."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        # Fill cache to limit
        manager.prompts_cache = {f'prompt_{i}': {'content': 'test'} for i in range(MAX_CUSTOM_PROMPTS)}

        with pytest.raises(ValueError, match='Maximum custom prompts'):
            manager.save_custom_prompt(name='one_too_many', content='Valid prompt content', category='kb')

    def test_list_custom_prompts_all(self, tmp_path):
        """Test listing all custom prompts."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        manager.prompts_cache = {
            'prompt1': {'content': 'Content 1', 'category': 'kb', 'updated_at': '2025-01-02'},
            'prompt2': {'content': 'Content 2', 'category': 'ab', 'updated_at': '2025-01-01'},
        }

        prompts = manager.list_custom_prompts()

        assert len(prompts) == 2
        # Should be sorted by updated_at descending
        assert prompts[0]['name'] == 'prompt1'
        assert prompts[1]['name'] == 'prompt2'

    def test_list_custom_prompts_filtered_by_category(self, tmp_path):
        """Test listing custom prompts filtered by category."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        manager.prompts_cache = {
            'kb_prompt': {'content': 'KB content', 'category': 'kb'},
            'ab_prompt': {'content': 'AB content', 'category': 'ab'},
            'kb_prompt2': {'content': 'KB content 2', 'category': 'kb'},
        }

        kb_prompts = manager.list_custom_prompts(category='kb')

        assert len(kb_prompts) == 2
        assert all(p['category'] == 'kb' for p in kb_prompts)

    def test_get_custom_prompt_exists(self, tmp_path):
        """Test getting an existing custom prompt."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        manager.prompts_cache = {'test_prompt': {'content': 'Test content', 'category': 'kb'}}

        prompt = manager.get_custom_prompt('test_prompt')

        assert prompt is not None
        assert prompt['content'] == 'Test content'

    def test_get_custom_prompt_not_exists(self, tmp_path):
        """Test getting a nonexistent custom prompt returns None."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        prompt = manager.get_custom_prompt('nonexistent')

        assert prompt is None

    def test_delete_custom_prompt_exists(self, tmp_path):
        """Test deleting an existing custom prompt."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        manager.prompts_cache = {'test_prompt': {'content': 'Test content'}}

        result = manager.delete_custom_prompt('test_prompt')

        assert result is True
        assert 'test_prompt' not in manager.prompts_cache
        assert storage_file.exists()

    def test_delete_custom_prompt_not_exists(self, tmp_path):
        """Test deleting a nonexistent custom prompt returns False."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        result = manager.delete_custom_prompt('nonexistent')

        assert result is False

    def test_update_custom_prompt_content(self, tmp_path):
        """Test updating custom prompt content."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        manager.prompts_cache = {
            'test_prompt': {'content': 'Old content', 'description': 'Old desc', 'updated_at': '2025-01-01'}
        }

        manager.update_custom_prompt('test_prompt', content='New content')

        assert manager.prompts_cache['test_prompt']['content'] == 'New content'
        assert manager.prompts_cache['test_prompt']['updated_at'] != '2025-01-01'

    def test_update_custom_prompt_description(self, tmp_path):
        """Test updating custom prompt description."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        manager.prompts_cache = {
            'test_prompt': {'content': 'Content', 'description': 'Old', 'updated_at': '2025-01-01'}
        }

        manager.update_custom_prompt('test_prompt', description='New description')

        assert manager.prompts_cache['test_prompt']['description'] == 'New description'
        assert manager.prompts_cache['test_prompt']['content'] == 'Content'

    def test_update_custom_prompt_not_exists(self, tmp_path):
        """Test updating nonexistent prompt raises error."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        with pytest.raises(ValueError, match='not found'):
            manager.update_custom_prompt('nonexistent', content='New content')

    def test_update_custom_prompt_invalid_content(self, tmp_path):
        """Test updating with invalid content raises error."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        manager.prompts_cache = {'test_prompt': {'content': 'Valid content'}}

        with pytest.raises(ValueError, match='Prompt validation failed'):
            manager.update_custom_prompt('test_prompt', content='')

    def test_reset_to_default_kb(self, tmp_path):
        """Test resetting KB prompt to default."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        session_state = {'kb_system_prompt': 'Custom prompt'}

        default = manager.reset_to_default(session_state, 'kb')

        assert default == KB_SYSTEM_PROMPT
        assert session_state['kb_system_prompt'] == KB_SYSTEM_PROMPT

    def test_reset_to_default_ab_analysis(self, tmp_path):
        """Test resetting A/B analysis prompt to default."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        session_state = {'ab_analysis_prompt': 'Custom prompt'}

        default = manager.reset_to_default(session_state, 'ab_analysis')

        assert default == AB_ANALYSIS_PROMPT
        assert session_state['ab_analysis_prompt'] == AB_ANALYSIS_PROMPT

    def test_export_prompts(self, tmp_path):
        """Test exporting prompts as JSON string."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        manager.prompts_cache = {
            'prompt1': {'content': 'Content 1', 'category': 'kb'},
            'prompt2': {'content': 'Content 2', 'category': 'ab'},
        }

        exported = manager.export_prompts()

        # Should be valid JSON
        parsed = json.loads(exported)
        assert len(parsed) == 2
        assert 'prompt1' in parsed
        assert 'prompt2' in parsed

    def test_export_prompts_empty(self, tmp_path):
        """Test exporting empty prompts."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        exported = manager.export_prompts()

        parsed = json.loads(exported)
        assert parsed == {}

    def test_import_prompts_merge(self, tmp_path):
        """Test importing prompts with merge."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        manager.prompts_cache = {'existing': {'content': 'Existing'}}

        import_data = json.dumps({'new_prompt': {'content': 'New content', 'category': 'kb'}})

        count = manager.import_prompts(import_data, merge=True)

        assert count == 1
        assert 'existing' in manager.prompts_cache
        assert 'new_prompt' in manager.prompts_cache

    def test_import_prompts_replace(self, tmp_path):
        """Test importing prompts with replace."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        manager.prompts_cache = {'existing': {'content': 'Existing'}}

        import_data = json.dumps({'new_prompt': {'content': 'New content'}})

        count = manager.import_prompts(import_data, merge=False)

        assert count == 1
        assert 'existing' not in manager.prompts_cache
        assert 'new_prompt' in manager.prompts_cache

    def test_import_prompts_invalid_json(self, tmp_path):
        """Test importing invalid JSON raises error."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        with pytest.raises(ValueError, match='Invalid JSON'):
            manager.import_prompts('{ invalid json }')

    def test_import_prompts_not_dict(self, tmp_path):
        """Test importing non-dictionary JSON raises error."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        with pytest.raises(ValueError, match='must be an object'):
            manager.import_prompts('["not", "a", "dict"]')

    def test_import_prompts_exceeds_limit_merge(self, tmp_path):
        """Test importing prompts that would exceed limit raises error."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        # Fill cache near limit
        manager.prompts_cache = {f'prompt_{i}': {'content': 'test'} for i in range(MAX_CUSTOM_PROMPTS - 1)}

        # Try to import 2 prompts (would exceed limit)
        import_data = json.dumps({'new1': {'content': 'test'}, 'new2': {'content': 'test'}})

        with pytest.raises(ValueError, match='exceed maximum prompts'):
            manager.import_prompts(import_data, merge=True)

    def test_import_prompts_exceeds_limit_replace(self, tmp_path):
        """Test importing too many prompts with replace raises error."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        # Create import data exceeding limit
        import_data = json.dumps({f'prompt_{i}': {'content': 'test'} for i in range(MAX_CUSTOM_PROMPTS + 1)})

        with pytest.raises(ValueError, match='exceed maximum prompts'):
            manager.import_prompts(import_data, merge=False)

    def test_validate_prompt(self, tmp_path):
        """Test prompt validation wrapper."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        errors, warnings = manager.validate_prompt('Valid prompt content for testing')

        assert len(errors) == 0
        # May or may not have warnings

    def test_validate_prompt_empty(self, tmp_path):
        """Test prompt validation fails for empty content."""
        storage_file = tmp_path / 'prompts.json'
        manager = PromptManager(storage_path=str(storage_file))

        errors, warnings = manager.validate_prompt('')

        assert len(errors) > 0
        assert any('empty' in e.lower() for e in errors)
