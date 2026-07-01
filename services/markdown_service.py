"""Markdown processing service.

Provides reading and basic structure extraction from
Markdown (.md) files in the workspace.
"""

from typing import Any
import re
from config import settings
from utils.logger import get_logger
from utils.sanitizer import sanitize_path, truncate_text

logger = get_logger(__name__)


def read_markdown(file_path: str) -> dict[str, Any]:
    """Read a Markdown file and extract its structure.

    Args:
        file_path: Relative path to .md within workspace.

    Returns:
        Dict with file_path, headings, content, and word_count.
    """
    target = sanitize_path(file_path, settings.WORKSPACE_DIR)

    if not target.exists():
        raise FileNotFoundError(f"Markdown file not found: {file_path}")

    logger.info("Reading Markdown: %s", target)

    content = target.read_text(encoding="utf-8", errors="replace")

    # Extract headings
    headings = re.findall(r'^(#{1,6})\s+(.+)$', content, re.MULTILINE)
    heading_list = [
        {"level": len(hashes), "text": text.strip()}
        for hashes, text in headings
    ]

    # Word count
    words = len(content.split())

    return {
        "file_path": str(file_path),
        "headings": heading_list,
        "heading_count": len(heading_list),
        "word_count": words,
        "line_count": content.count("\n") + 1,
        "content": truncate_text(content),
    }


def extract_links(file_path: str) -> dict[str, Any]:
    """Extract all links from a Markdown file.

    Args:
        file_path: Relative path to .md within workspace.

    Returns:
        Dict with file_path and list of links found.
    """
    target = sanitize_path(file_path, settings.WORKSPACE_DIR)

    if not target.exists():
        raise FileNotFoundError(f"Markdown file not found: {file_path}")

    logger.info("Extracting links from: %s", target)

    content = target.read_text(encoding="utf-8", errors="replace")

    # Match [text](url) patterns
    links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content)
    link_list = [
        {"text": text, "url": url}
        for text, url in links
    ]

    return {
        "file_path": str(file_path),
        "links": link_list,
        "count": len(link_list),
    }
