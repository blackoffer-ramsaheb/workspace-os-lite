"""Services package for WorkspaceOS Lite."""

from .csv_service import read_csv_summary, query_csv
from .pdf_service import read_pdf, search_pdf
from .database_service import NoteManager
from .report_service import generate_report
from .docx_service import read_docx, get_docx_metadata
from .markdown_service import read_markdown, extract_links
from .search_service import search_workspace
