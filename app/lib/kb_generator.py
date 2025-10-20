"""
Knowledge Base Generator
Converts business text into structured KB snippets using Gemini.
"""

import os
from pathlib import Path
from typing import Optional
from datetime import datetime

from .gemini_client import GeminiClient


class KBGenerator:
    """Generates Knowledge Base snippets from business documentation."""

    def __init__(self, client: Optional[GeminiClient] = None):
        """
        Initialize KB Generator.

        Args:
            client: GeminiClient instance. Creates new one if not provided.
        """
        self.client = client or GeminiClient()
        self.default_system_prompt = self._load_default_prompt()

    def _load_default_prompt(self) -> str:
        """Load default system prompt from file."""
        prompt_path = Path(__file__).parent.parent / "prompts" / "kb_system_prompt.txt"
        try:
            with open(prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            # Fallback if file doesn't exist
            return """Jesteś ekspertem w przetwarzaniu dokumentacji biznesowej na snippety bazy wiedzy.
Przekształć dostarczony tekst w format Q&A, gdzie każdy snippet jest samowystarczalny i konkretny."""

    def generate_snippets(
        self,
        business_text: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7
    ) -> str:
        """
        Generate KB snippets from business text.

        Args:
            business_text: Raw business documentation/text
            system_prompt: Custom system prompt (uses default if None)
            temperature: Sampling temperature for generation

        Returns:
            Generated KB snippets as formatted text
        """
        if not business_text.strip():
            raise ValueError("Business text cannot be empty")

        # Use custom prompt or default
        prompt_to_use = system_prompt or self.default_system_prompt

        # Prepare user prompt
        user_prompt = f"""Przetworz poniższy tekst biznesowy na snippety bazy wiedzy:

---
{business_text}
---

Wygeneruj snippety zgodnie z instrukcjami."""

        # Generate using Gemini Flash
        try:
            snippets = self.client.generate_with_flash(
                prompt=user_prompt,
                system_instruction=prompt_to_use,
                temperature=temperature
            )
            return snippets

        except Exception as e:
            raise Exception(f"Failed to generate KB snippets: {str(e)}")

    def save_snippets(
        self,
        snippets: str,
        filename: Optional[str] = None,
        output_dir: str = "data"
    ) -> str:
        """
        Save generated snippets to file.

        Args:
            snippets: Generated snippets text
            filename: Custom filename (auto-generated if None)
            output_dir: Output directory

        Returns:
            Path to saved file
        """
        # Create output directory if doesn't exist
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Generate filename if not provided
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"kb_snippets_{timestamp}.txt"

        # Full file path
        file_path = output_path / filename

        # Save snippets
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(snippets)

        return str(file_path)

    def generate_and_save(
        self,
        business_text: str,
        system_prompt: Optional[str] = None,
        filename: Optional[str] = None,
        output_dir: str = "data",
        temperature: float = 0.7
    ) -> tuple[str, str]:
        """
        Generate and save KB snippets in one operation.

        Args:
            business_text: Raw business documentation/text
            system_prompt: Custom system prompt (uses default if None)
            filename: Custom filename (auto-generated if None)
            output_dir: Output directory
            temperature: Sampling temperature for generation

        Returns:
            Tuple of (snippets_text, saved_file_path)
        """
        # Generate snippets
        snippets = self.generate_snippets(
            business_text=business_text,
            system_prompt=system_prompt,
            temperature=temperature
        )

        # Save to file
        file_path = self.save_snippets(
            snippets=snippets,
            filename=filename,
            output_dir=output_dir
        )

        return snippets, file_path
