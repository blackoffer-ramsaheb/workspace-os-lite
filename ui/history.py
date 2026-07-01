"""Conversation history management for the UI.

Provides functions to save and load chat history
from a lightweight JSON file.
"""

import json
from typing import Any
from pathlib import Path
from config import settings
from utils.logger import get_logger

logger = get_logger(__name__)

_HISTORY_FILE = settings.DATA_DIR / "history.json"


def save_history(messages: list[dict[str, Any]]) -> None:
    """Save conversation messages to the history file.

    Only the last N messages are kept to stay lightweight.

    Args:
        messages: List of message dicts with role, content keys.
    """
    # Keep only last 50 messages to stay lightweight
    trimmed = messages[-50:] if len(messages) > 50 else messages

    try:
        _HISTORY_FILE.write_text(
            json.dumps(trimmed, indent=2, default=str),
            encoding="utf-8",
        )
        logger.debug("Saved %d messages to history", len(trimmed))
    except Exception as e:
        logger.error("Failed to save history: %s", str(e))


def load_history() -> list[dict[str, Any]]:
    """Load conversation history from the history file.

    Returns:
        List of message dicts, or empty list if no history.
    """
    if not _HISTORY_FILE.exists():
        return []

    try:
        content = _HISTORY_FILE.read_text(encoding="utf-8")
        data = json.loads(content)
        if isinstance(data, list):
            logger.debug("Loaded %d messages from history", len(data))
            return data
        return []
    except (json.JSONDecodeError, Exception) as e:
        logger.error("Failed to load history: %s", str(e))
        return []


def clear_history() -> None:
    """Clear the saved history file."""
    try:
        _HISTORY_FILE.write_text("[]", encoding="utf-8")
        logger.info("History cleared")
    except Exception as e:
        logger.error("Failed to clear history: %s", str(e))
