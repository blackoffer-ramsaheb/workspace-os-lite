"""Report generation service.

Generates structured reports in TXT or DOCX format.
Reports are saved to workspace/reports/.
"""

from typing import Any
from pathlib import Path
from docx import Document
from config import settings
from utils.logger import get_logger
from utils.sanitizer import sanitize_filename

logger = get_logger(__name__)


def generate_report(
    title: str,
    content: str,
    format: str = "txt",
) -> dict[str, Any]:
    """Generate a report document.

    Args:
        title: Report title (used as filename).
        content: Report body text.
        format: Output format — 'txt' or 'docx'.

    Returns:
        Dict with file_path, format, title, and status.
    """
    format = format.lower().strip()
    if format not in ("txt", "docx"):
        raise ValueError(f"Unsupported format: '{format}'. Use 'txt' or 'docx'.")

    safe_name = sanitize_filename(title)
    reports_dir = settings.WORKSPACE_DIR / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    if format == "txt":
        file_path = reports_dir / f"{safe_name}.txt"
        report_text = f"{title}\n{'=' * len(title)}\n\n{content}\n"
        file_path.write_text(report_text, encoding="utf-8")
    else:
        file_path = reports_dir / f"{safe_name}.docx"
        doc = Document()
        doc.add_heading(title, level=1)
        doc.add_paragraph(content)
        doc.save(str(file_path))

    logger.info("Report generated: %s", file_path)

    return {
        "file_path": str(file_path.relative_to(settings.ROOT_DIR)),
        "format": format,
        "title": title,
        "status": "generated",
    }
