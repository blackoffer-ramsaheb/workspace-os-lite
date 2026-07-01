"""Reports MCP server.

Delegates to the report_service for generating
TXT and DOCX reports in the workspace.
"""

from typing import Any
from services.report_service import generate_report as _generate
from utils.logger import get_logger

logger = get_logger(__name__)


def generate_report(
    title: str,
    content: str,
    format: str = "txt",
) -> dict[str, Any]:
    """Generate a report document in workspace/reports/.

    Args:
        title: Report title (used as filename).
        content: Report body text.
        format: Output format — 'txt' or 'docx'.

    Returns:
        Dict with file_path, format, title, and status.
    """
    logger.info("Generating %s report: %s", format, title)
    return _generate(title=title, content=content, format=format)
