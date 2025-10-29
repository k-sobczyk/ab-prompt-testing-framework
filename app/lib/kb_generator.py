"""Knowledge Base Generator - converts business text into structured KB snippets."""

from datetime import datetime
from pathlib import Path

from app.lib.common.constants import DEFAULT_OUTPUT_DIR, DEFAULT_TEMPERATURE_KB
from app.lib.common.errors import InvalidPromptError
from app.lib.prompts.kb_system_prompt import KB_SYSTEM_PROMPT, kb_user_prompt
from app.lib.services.gemini import GeminiClient


class KBGenerator:
    """Generates Knowledge Base snippets from business documentation."""

    def __init__(self, client: GeminiClient | None = None):
        """Initialize KB Generator with optional GeminiClient."""
        self.client = client or GeminiClient()
        self.default_system_prompt = KB_SYSTEM_PROMPT

    async def generate_snippets(
        self, business_text: str, system_prompt: str | None = None, temperature: float = DEFAULT_TEMPERATURE_KB
    ) -> str:
        """Generate KB snippets from business text using Gemini Flash (async)."""
        if not business_text.strip():
            raise InvalidPromptError('Business text cannot be empty')

        prompt_to_use = system_prompt or self.default_system_prompt
        user_prompt = kb_user_prompt(business_text)

        try:
            snippets = await self.client.generate_with_flash_async(
                prompt=user_prompt, system_instruction=prompt_to_use, temperature=temperature
            )
            return snippets

        except Exception as e:
            raise Exception(f'Failed to generate KB snippets: {str(e)}') from e

    def save_snippets(self, snippets: str, filename: str | None = None, output_dir: str = DEFAULT_OUTPUT_DIR) -> str:
        """Save generated snippets to file (auto-generates filename if not provided)."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'kb_snippets_{timestamp}.txt'

        file_path = output_path / filename

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(snippets)

        return str(file_path)

    async def generate_and_save(
        self,
        business_text: str,
        system_prompt: str | None = None,
        filename: str | None = None,
        output_dir: str = DEFAULT_OUTPUT_DIR,
        temperature: float = DEFAULT_TEMPERATURE_KB,
    ) -> tuple[str, str]:
        """Generate and save KB snippets in one operation (async)."""
        snippets = await self.generate_snippets(
            business_text=business_text, system_prompt=system_prompt, temperature=temperature
        )

        file_path = self.save_snippets(snippets=snippets, filename=filename, output_dir=output_dir)

        return snippets, file_path
