"""Database service for notes management.

Provides CRUD operations for notes stored in SQLite.
The database is created automatically on first use.
"""

import sqlite3
from typing import Any
from datetime import datetime
from pathlib import Path
from utils.logger import get_logger

logger = get_logger(__name__)


class NoteManager:
    """Manages notes in a SQLite database."""

    def __init__(self, db_path: Path) -> None:
        """Initialize with database path.

        Args:
            db_path: Path to the SQLite database file.
        """
        self._db_path = db_path
        self._ensure_table()

    def _get_connection(self) -> sqlite3.Connection:
        """Create a new database connection."""
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _ensure_table(self) -> None:
        """Create the notes table if it doesn't exist."""
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            conn.commit()
        logger.info("Notes table ensured at: %s", self._db_path)

    def create_note(self, title: str, content: str) -> dict[str, Any]:
        """Create a new note.

        Args:
            title: Note title.
            content: Note content.

        Returns:
            Dict with id, title, and status.
        """
        now = datetime.now().isoformat()
        with self._get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO notes (title, content, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (title, content, now, now),
            )
            conn.commit()
            note_id = cursor.lastrowid

        logger.info("Created note #%d: %s", note_id, title)
        return {
            "id": note_id,
            "title": title,
            "status": "created",
        }

    def list_notes(self) -> dict[str, Any]:
        """List all notes (titles and dates only).

        Returns:
            Dict with notes list and count.
        """
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT id, title, created_at FROM notes ORDER BY created_at DESC"
            ).fetchall()

        notes = [
            {"id": row["id"], "title": row["title"], "created_at": row["created_at"]}
            for row in rows
        ]

        return {
            "notes": notes,
            "count": len(notes),
        }

    def get_note(self, note_id: int) -> dict[str, Any]:
        """Get a note by ID.

        Args:
            note_id: The note's primary key.

        Returns:
            Dict with full note details.

        Raises:
            ValueError: If note not found.
        """
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT id, title, content, created_at, updated_at FROM notes WHERE id = ?",
                (note_id,),
            ).fetchone()

        if row is None:
            raise ValueError(f"Note #{note_id} not found")

        return {
            "id": row["id"],
            "title": row["title"],
            "content": row["content"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def search_notes(self, keyword: str) -> dict[str, Any]:
        """Search notes by keyword in title or content.

        Args:
            keyword: Search term.

        Returns:
            Dict with matching notes and count.
        """
        if not keyword.strip():
            raise ValueError("Search keyword cannot be empty")

        pattern = f"%{keyword}%"
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT id, title, created_at FROM notes "
                "WHERE title LIKE ? OR content LIKE ? "
                "ORDER BY created_at DESC",
                (pattern, pattern),
            ).fetchall()

        results = [
            {"id": row["id"], "title": row["title"], "created_at": row["created_at"]}
            for row in rows
        ]

        return {
            "keyword": keyword,
            "results": results,
            "count": len(results),
        }

    def delete_note(self, note_id: int) -> dict[str, Any]:
        """Delete a note by ID.

        Args:
            note_id: The note's primary key.

        Returns:
            Dict with id and status.

        Raises:
            ValueError: If note not found.
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM notes WHERE id = ?",
                (note_id,),
            )
            conn.commit()

        if cursor.rowcount == 0:
            raise ValueError(f"Note #{note_id} not found")

        logger.info("Deleted note #%d", note_id)
        return {
            "id": note_id,
            "status": "deleted",
        }
