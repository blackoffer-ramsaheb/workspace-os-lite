"""WorkspaceOS Lite - Main Application Entry Point.

A Fully Local AI Workspace powered by Ollama + MCP.
Wires together all components: LLM, MCP, Services, Agent, UI.
"""

import streamlit as st
from config import settings
from utils.logger import get_logger

logger = get_logger(__name__)


def init_agent():
    """Initialize the WorkspaceAgent with all tools registered.

    Cached in session_state to avoid re-creation on Streamlit reruns.

    Returns:
        Tuple of (WorkspaceAgent, bool) — agent and Ollama health.
    """
    if (
        "agent" in st.session_state
        and "ollama_healthy" in st.session_state
    ):
        return st.session_state.agent, st.session_state.ollama_healthy

    # --- LLM ---
    from llm.ollama import OllamaClient

    llm = OllamaClient(model=settings.OLLAMA_MODEL)
    ollama_healthy = llm.health()

    # --- Tool Registry ---
    from mcp.registry import ToolRegistry

    registry = ToolRegistry()

    # --- Register Tools ---

    # Calculator
    from mcp.servers.calculator import evaluate

    registry.register(
        name="calculate",
        description="Evaluate a mathematical expression",
        handler=evaluate,
        parameters={
            "expression": "Math expression string (e.g. '2 + 3 * 4')",
        },
    )

    # Filesystem
    from mcp.servers.filesystem import read_file, write_file, list_files

    registry.register(
        name="read_file",
        description="Read a text file from the workspace",
        handler=read_file,
        parameters={
            "file_path": "Relative file path within workspace",
        },
    )
    registry.register(
        name="write_file",
        description="Write content to a file in the workspace",
        handler=write_file,
        parameters={
            "file_path": "Relative file path within workspace",
            "content": "Text content to write",
        },
    )
    registry.register(
        name="list_files",
        description="List files in a workspace directory",
        handler=list_files,
        parameters={
            "directory": "Relative directory path (default: '.')",
        },
    )

    # CSV and Excel
    from services.csv_service import read_csv_summary, query_csv

    registry.register(
        name="read_csv",
        description="Get summary statistics of a CSV or Excel (.xlsx, .xls) data file",
        handler=read_csv_summary,
        parameters={
            "file_path": "Relative path to CSV or Excel file in workspace",
        },
    )
    registry.register(
        name="query_csv",
        description=(
            "Query a CSV or Excel file "
            "(sum, mean, max, min, count, unique, filter, sort)"
        ),
        handler=query_csv,
        parameters={
            "file_path": "Relative path to CSV or Excel file",
            "column": "Column name",
            "operation": (
                "One of: sum, mean, max, min, "
                "count, unique, filter, sort"
            ),
            "value": "Filter value (required for 'filter' operation)",
        },
    )

    # PDF
    from services.pdf_service import read_pdf, search_pdf

    registry.register(
        name="read_pdf",
        description="Read text from a PDF file",
        handler=read_pdf,
        parameters={
            "file_path": "Relative path to PDF in workspace",
            "max_pages": "Maximum pages to read (default: 5)",
        },
    )
    registry.register(
        name="search_pdf",
        description="Search for a keyword in a PDF file",
        handler=search_pdf,
        parameters={
            "file_path": "Relative path to PDF in workspace",
            "keyword": "Search keyword",
        },
    )

    # Notes (Database)
    from services.database_service import NoteManager

    note_manager = NoteManager(db_path=settings.DB_PATH)

    registry.register(
        name="create_note",
        description="Create a new note",
        handler=note_manager.create_note,
        parameters={
            "title": "Note title",
            "content": "Note content",
        },
    )
    registry.register(
        name="list_notes",
        description="List all saved notes",
        handler=note_manager.list_notes,
        parameters={},
    )
    registry.register(
        name="get_note",
        description="Get a note by its ID",
        handler=note_manager.get_note,
        parameters={
            "note_id": "The note's ID number",
        },
    )
    registry.register(
        name="search_notes",
        description="Search notes by keyword",
        handler=note_manager.search_notes,
        parameters={
            "keyword": "Search term",
        },
    )
    registry.register(
        name="delete_note",
        description="Delete a note by ID",
        handler=note_manager.delete_note,
        parameters={
            "note_id": "The note's ID number",
        },
    )

    # Reports
    from services.report_service import generate_report

    registry.register(
        name="generate_report",
        description="Generate a report document (txt or docx)",
        handler=generate_report,
        parameters={
            "title": "Report title",
            "content": "Report body text",
            "format": "Output format: 'txt' or 'docx' (default: 'txt')",
        },
    )

    # Word Documents (DOCX)
    from services.docx_service import read_docx

    registry.register(
        name="read_docx",
        description="Read text and metadata from a Word (.docx) document",
        handler=read_docx,
        parameters={
            "file_path": "Relative path to .docx file in workspace",
        },
    )

    # Markdown
    from services.markdown_service import read_markdown

    registry.register(
        name="read_markdown",
        description="Read and analyze structure of a Markdown (.md) file",
        handler=read_markdown,
        parameters={
            "file_path": "Relative path to .md file in workspace",
        },
    )

    # Search Workspace
    from services.search_service import search_workspace

    registry.register(
        name="search_workspace",
        description="Search for a keyword across all text files in the workspace",
        handler=search_workspace,
        parameters={
            "keyword": "Keyword to search for",
            "directory": "Relative subdirectory to search (default: '.')",
        },
    )

    # Whitelisted Commands
    from mcp.servers.terminal import run_command

    registry.register(
        name="run_command",
        description="Run a safe, whitelisted read-only system command in the workspace",
        handler=run_command,
        parameters={
            "command": "Whitelisted command name (e.g. 'dir', 'tree', 'python_version', 'pip_list')",
        },
    )

    # --- MCP Client ---
    from mcp.client import MCPClient

    mcp_client = MCPClient(registry=registry)

    # --- Agent ---
    from agent.agent import WorkspaceAgent

    agent = WorkspaceAgent(
        llm=llm,
        registry=registry,
        mcp_client=mcp_client,
    )

    # Cache in session state
    st.session_state.agent = agent
    st.session_state.ollama_healthy = ollama_healthy

    logger.info(
        "Agent initialized with %d tools. Ollama: %s",
        len(registry.available_tools()),
        "healthy" if ollama_healthy else "unavailable",
    )

    return agent, ollama_healthy


def main() -> None:
    """Main Streamlit application."""
    st.set_page_config(
        page_title=settings.APP_NAME,
        page_icon="🧠",
        layout="wide",
    )

    st.title(f"🧠 {settings.APP_NAME}")
    st.caption(settings.APP_DESCRIPTION)

    # Initialize agent
    agent, ollama_healthy = init_agent()

    # Render sidebar
    from ui.sidebar import render_sidebar

    render_sidebar(
        ollama_healthy=ollama_healthy,
        tools=agent.tools,
    )

    # Render tool log
    from ui.tool_log import render_tool_log

    render_tool_log()

    # Render chat interface
    from ui.chat import render_chat

    if ollama_healthy:
        render_chat(agent=agent)
    else:
        st.error(
            "❌ Ollama is not running. Please start Ollama first:\n\n"
            "```bash\nollama serve\n```\n\n"
            "Then pull the model:\n\n"
            f"```bash\nollama pull {settings.OLLAMA_MODEL}\n```"
        )


if __name__ == "__main__":
    main()