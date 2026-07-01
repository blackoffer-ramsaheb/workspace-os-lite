"""SQLite MCP server.

Delegates to the database_service NoteManager for
CRUD operations on notes stored in SQLite.
"""

from typing import Any
from config import settings
from services.database_service import NoteManager
from utils.logger import get_logger

logger = get_logger(__name__)

# Module-level singleton — created once, reused across calls
_note_manager: NoteManager | None = None


def _get_manager() -> NoteManager:
    """Lazy-initialize the NoteManager singleton."""
    global _note_manager
    if _note_manager is None:
        _note_manager = NoteManager(db_path=settings.DB_PATH)
    return _note_manager


def create_note(title: str, content: str) -> dict[str, Any]:
    """Create a new note.

    Args:
        title: Note title.
        content: Note body text.

    Returns:
        Dict with id, title, and status.
    """
    logger.info("Creating note: %s", title)
    return _get_manager().create_note(title=title, content=content)


def list_notes() -> dict[str, Any]:
    """List all saved notes.

    Returns:
        Dict with notes list and count.
    """
    logger.info("Listing notes")
    return _get_manager().list_notes()


def get_note(note_id: int) -> dict[str, Any]:
    """Get a note by ID.

    Args:
        note_id: The note's primary key.

    Returns:
        Dict with full note details.
    """
    logger.info("Getting note #%s", note_id)
    return _get_manager().get_note(note_id=int(note_id))


def search_notes(keyword: str) -> dict[str, Any]:
    """Search notes by keyword.

    Args:
        keyword: Search term for title/content matching.

    Returns:
        Dict with matching results and count.
    """
    logger.info("Searching notes for: %s", keyword)
    return _get_manager().search_notes(keyword=keyword)


def delete_note(note_id: int) -> dict[str, Any]:
    """Delete a note by ID.

    Args:
        note_id: The note's primary key.

    Returns:
        Dict with id and status.
    """
    logger.info("Deleting note #%s", note_id)
    return _get_manager().delete_note(note_id=int(note_id))
