"""DOCX document service.

Provides reading and text extraction from Word (.docx) documents.
Uses python-docx for parsing — memory efficient.
"""

from typing import Any
from pathlib import Path
from docx import Document
from config import settings
from utils.logger import get_logger
from utils.sanitizer import sanitize_path, truncate_text

logger = get_logger(__name__)


def read_docx(file_path: str) -> dict[str, Any]:
    """Read text from a Word document.

    Args:
        file_path: Relative path to .docx within workspace.

    Returns:
        Dict with file_path, paragraphs count, and extracted text.
    """
    target = sanitize_path(file_path, settings.WORKSPACE_DIR)

    if not target.exists():
        raise FileNotFoundError(f"Document not found: {file_path}")

    if target.suffix.lower() != ".docx":
        raise ValueError(f"Not a DOCX file: {file_path}")

    logger.info("Reading DOCX: %s", target)

    doc = Document(str(target))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    full_text = "\n".join(paragraphs)

    return {
        "file_path": str(file_path),
        "paragraph_count": len(paragraphs),
        "text": truncate_text(full_text),
    }


def get_docx_metadata(file_path: str) -> dict[str, Any]:
    """Extract metadata from a Word document.

    Args:
        file_path: Relative path to .docx within workspace.

    Returns:
        Dict with file_path, title, author, and other metadata.
    """
    target = sanitize_path(file_path, settings.WORKSPACE_DIR)

    if not target.exists():
        raise FileNotFoundError(f"Document not found: {file_path}")

    logger.info("Reading DOCX metadata: %s", target)

    doc = Document(str(target))
    props = doc.core_properties

    return {
        "file_path": str(file_path),
        "title": props.title or "",
        "author": props.author or "",
        "created": str(props.created) if props.created else "",
        "modified": str(props.modified) if props.modified else "",
        "paragraph_count": len(doc.paragraphs),
    }
