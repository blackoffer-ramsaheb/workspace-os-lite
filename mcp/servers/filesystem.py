"""Filesystem MCP server.

Provides safe file reading, writing, and listing within the workspace.
All paths are sanitized to prevent directory traversal.
"""

from typing import Any
from pathlib import Path
from config import settings
from utils.logger import get_logger
from utils.sanitizer import sanitize_path, sanitize_filename, truncate_text

logger = get_logger(__name__)

_READABLE_EXTENSIONS = {
    ".txt", ".md", ".json", ".py", ".log",
    ".csv", ".yaml", ".yml", ".toml", ".ini",
    ".xml", ".html", ".css", ".js",
}


def read_file(file_path: str) -> dict[str, Any]:
    """Read a text file from the workspace.

    Args:
        file_path: Relative path within the workspace directory.

    Returns:
        Dict with file_path, content (truncated), size_bytes, and line_count.
    """
    target = sanitize_path(file_path, settings.WORKSPACE_DIR)

    if not target.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if not target.is_file():
        raise ValueError(f"Not a file: {file_path}")

    suffix = target.suffix.lower()
    if suffix not in _READABLE_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type: {suffix}. "
            f"Supported: {', '.join(sorted(_READABLE_EXTENSIONS))}"
        )

    logger.info("Reading file: %s", target)
    content = target.read_text(encoding="utf-8", errors="replace")

    return {
        "file_path": str(file_path),
        "content": truncate_text(content),
        "size_bytes": target.stat().st_size,
        "line_count": content.count("\n") + 1,
    }


def write_file(file_path: str, content: str) -> dict[str, Any]:
    """Write content to a text file in the workspace.

    Args:
        file_path: Relative path within workspace.
        content: Text content to write.

    Returns:
        Dict with file_path, bytes_written, and status.
    """
    target = sanitize_path(file_path, settings.WORKSPACE_DIR)

    # Create parent directories if needed
    target.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Writing file: %s", target)
    target.write_text(content, encoding="utf-8")

    return {
        "file_path": str(file_path),
        "bytes_written": len(content.encode("utf-8")),
        "status": "created",
    }


def list_files(directory: str = ".") -> dict[str, Any]:
    """List files in a workspace subdirectory.

    Args:
        directory: Relative directory path within workspace.

    Returns:
        Dict with directory, files list, and count.
    """
    target = sanitize_path(directory, settings.WORKSPACE_DIR)

    if not target.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    if not target.is_dir():
        raise ValueError(f"Not a directory: {directory}")

    logger.info("Listing files in: %s", target)

    files = []
    for item in sorted(target.iterdir()):
        entry = {
            "name": item.name,
            "is_dir": item.is_dir(),
        }
        if item.is_file():
            entry["size_bytes"] = item.stat().st_size
        files.append(entry)

    return {
        "directory": str(directory),
        "files": files,
        "count": len(files),
    }
