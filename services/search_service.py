"""Search service for workspace files.

Provides keyword search across text files in the workspace.
Lightweight — no embeddings, no vector DB, just string matching.
"""

from typing import Any
from pathlib import Path
from config import settings
from utils.logger import get_logger
from utils.sanitizer import sanitize_path

logger = get_logger(__name__)

_SEARCHABLE_EXTENSIONS = {
    ".txt", ".md", ".json", ".py", ".log",
    ".csv", ".yaml", ".yml", ".toml", ".ini",
    ".xml", ".html", ".css", ".js",
}


def search_workspace(
    keyword: str,
    directory: str = ".",
    max_results: int = 20,
) -> dict[str, Any]:
    """Search for a keyword across all text files in workspace.

    Case-insensitive search across all supported file types.

    Args:
        keyword: Search term.
        directory: Subdirectory within workspace to search.
        max_results: Maximum matches to return.

    Returns:
        Dict with keyword, matches list, and total count.
    """
    if not keyword.strip():
        raise ValueError("Search keyword cannot be empty")

    target_dir = sanitize_path(directory, settings.WORKSPACE_DIR)

    if not target_dir.exists() or not target_dir.is_dir():
        raise FileNotFoundError(f"Directory not found: {directory}")

    logger.info(
        "Searching workspace for '%s' in %s", keyword, target_dir
    )

    keyword_lower = keyword.lower()
    matches: list[dict[str, Any]] = []

    for file_path in target_dir.rglob("*"):
        if len(matches) >= max_results:
            break

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in _SEARCHABLE_EXTENSIONS:
            continue

        try:
            content = file_path.read_text(
                encoding="utf-8", errors="replace"
            )
        except Exception:
            continue

        lines = content.splitlines()
        for line_num, line in enumerate(lines, 1):
            if keyword_lower in line.lower():
                # Relative path from workspace
                rel_path = file_path.relative_to(
                    settings.WORKSPACE_DIR
                )
                snippet = line.strip()
                if len(snippet) > 150:
                    idx = snippet.lower().index(keyword_lower)
                    start = max(0, idx - 50)
                    end = min(len(snippet), idx + len(keyword) + 50)
                    snippet = snippet[start:end]
                    if start > 0:
                        snippet = "..." + snippet
                    if end < len(line.strip()):
                        snippet = snippet + "..."

                matches.append({
                    "file": str(rel_path),
                    "line": line_num,
                    "snippet": snippet,
                })

                if len(matches) >= max_results:
                    break

    return {
        "keyword": keyword,
        "directory": str(directory),
        "matches": matches,
        "total_matches": len(matches),
    }
