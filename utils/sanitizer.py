"""Path sanitization and text utilities for security.

Provides functions to safely resolve file paths within a base directory,
clean filenames, and truncate text for LLM context.
"""

import re
from pathlib import Path
from utils.logger import get_logger

logger = get_logger(__name__)


def sanitize_path(user_path: str, base_dir: Path) -> Path:
    """Resolve a user-provided path safely within base_dir.

    Prevents directory traversal attacks by ensuring the resolved
    path is within the allowed base directory.

    Args:
        user_path: The user-provided path string.
        base_dir: The allowed base directory.

    Returns:
        Resolved Path within base_dir.

    Raises:
        ValueError: If the path escapes base_dir.
    """
    base = base_dir.resolve()
    
    # Strip leading slashes/backslashes so pathlib does not treat it as an absolute path
    # and discard the base directory.
    clean_user_path = user_path.lstrip("/\\")

    # If the user path includes the workspace directory name as a prefix, strip it
    # to avoid resolving to base_dir/workspace/... (e.g. workspace/workspace/datasets/...)
    if clean_user_path.lower().startswith("workspace/"):
        clean_user_path = clean_user_path[len("workspace/"):]
    elif clean_user_path.lower().startswith("workspace\\"):
        clean_user_path = clean_user_path[len("workspace\\"):]
    elif clean_user_path.lower() == "workspace":
        clean_user_path = "."

    clean_user_path = clean_user_path.lstrip("/\\")
    target = (base / clean_user_path).resolve()

    if not str(target).startswith(str(base)):
        logger.warning("Path traversal attempt blocked: %s", user_path)
        raise ValueError(
            f"Access denied: path '{user_path}' is outside the workspace"
        )

    return target


def sanitize_filename(name: str) -> str:
    """Strip dangerous characters from a filename.

    Keeps only alphanumeric, dash, underscore, dot, and space.

    Args:
        name: Raw filename string.

    Returns:
        Cleaned filename containing only safe characters.

    Raises:
        ValueError: If cleaned name is empty.
    """
    cleaned = re.sub(r'[^\w\s\-.]', '', name).strip()
    if not cleaned:
        raise ValueError("Filename is empty after sanitization")
    return cleaned


def truncate_text(text: str, max_chars: int = 2000) -> str:
    """Truncate text to a maximum length for LLM context.

    Args:
        text: The text to potentially truncate.
        max_chars: Maximum allowed characters.

    Returns:
        Original text or truncated text with marker.
    """
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n... [truncated]"
