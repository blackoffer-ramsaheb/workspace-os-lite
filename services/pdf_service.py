"""PDF reader service.

Extracts text from PDF files in a memory-efficient way.
Only reads a limited number of pages to keep context small.
"""

from typing import Any
from pypdf import PdfReader
from config import settings
from utils.logger import get_logger
from utils.sanitizer import sanitize_path, truncate_text

logger = get_logger(__name__)


def read_pdf(file_path: str, max_pages: int = 5) -> dict[str, Any]:
    """Read text from the first N pages of a PDF.

    Memory-efficient: only processes limited pages.

    Args:
        file_path: Relative path to PDF within workspace.
        max_pages: Maximum number of pages to read (default 5).

    Returns:
        Dict with file_path, total_pages, pages_read, and text.
    """
    target = sanitize_path(file_path, settings.WORKSPACE_DIR)

    if not target.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    logger.info("Reading PDF: %s (max %d pages)", target, max_pages)

    reader = PdfReader(str(target))
    total_pages = len(reader.pages)
    pages_to_read = min(max_pages, total_pages)

    text_parts: list[str] = []
    for i in range(pages_to_read):
        page_text = reader.pages[i].extract_text() or ""
        text_parts.append(f"--- Page {i + 1} ---\n{page_text}")

    combined = "\n\n".join(text_parts)

    return {
        "file_path": str(file_path),
        "total_pages": total_pages,
        "pages_read": pages_to_read,
        "text": truncate_text(combined),
    }


def search_pdf(file_path: str, keyword: str) -> dict[str, Any]:
    """Search for a keyword across all pages of a PDF.

    Args:
        file_path: Relative path to PDF within workspace.
        keyword: Search term (case-insensitive).

    Returns:
        Dict with file_path, keyword, matches, and total_matches.
    """
    target = sanitize_path(file_path, settings.WORKSPACE_DIR)

    if not target.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    if not keyword.strip():
        raise ValueError("Keyword cannot be empty")

    logger.info("Searching PDF '%s' for keyword: %s", target, keyword)

    reader = PdfReader(str(target))
    keyword_lower = keyword.lower()
    matches: list[dict[str, Any]] = []

    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        if keyword_lower in text.lower():
            # Extract a snippet around the match
            idx = text.lower().index(keyword_lower)
            start = max(0, idx - 80)
            end = min(len(text), idx + len(keyword) + 80)
            snippet = text[start:end].strip()
            if start > 0:
                snippet = "..." + snippet
            if end < len(text):
                snippet = snippet + "..."

            matches.append({
                "page": i + 1,
                "snippet": snippet,
            })

    return {
        "file_path": str(file_path),
        "keyword": keyword,
        "matches": matches[:20],  # Cap at 20 matches
        "total_matches": len(matches),
    }
