"""
Prompt loader.
"""

from pathlib import Path

from config import settings


class PromptLoader:
    """
    Loads prompts from prompts directory.
    """

    @staticmethod
    def load(name: str) -> str:
        """
        Load prompt file.

        Example:
            system.md
        """

        path = settings.PROMPTS_DIR / name

        if not path.exists():
            return ""

        return path.read_text(
            encoding="utf-8"
        )