"""Conversation memory management.

Keeps a lightweight sliding window of recent messages.
No vector database, no embeddings — just a simple deque.
"""

from collections import deque
from models.schemas import ChatMessage
from utils.logger import get_logger

logger = get_logger(__name__)


class Memory:
    """Sliding-window conversation memory."""

    def __init__(self, max_messages: int = 10) -> None:
        """Initialize memory with a maximum message count.

        Args:
            max_messages: Maximum number of messages to retain.
        """
        self._messages: deque[ChatMessage] = deque(maxlen=max_messages)

    def add(self, role: str, content: str) -> None:
        """Add a message to memory.

        Args:
            role: 'user', 'assistant', or 'system'.
            content: Message text.
        """
        msg = ChatMessage(role=role, content=content)
        self._messages.append(msg)
        logger.debug(
            "Memory: added %s message (%d total)",
            role,
            len(self._messages),
        )

    def get_history(self) -> list[ChatMessage]:
        """Return all messages in memory."""
        return list(self._messages)

    def get_history_text(self) -> str:
        """Return conversation history as formatted text for LLM context.

        Returns:
            Formatted string of recent messages.
        """
        if not self._messages:
            return ""

        lines = []
        for msg in self._messages:
            lines.append(f"{msg.role}: {msg.content}")
        return "\n".join(lines)

    def clear(self) -> None:
        """Clear all messages from memory."""
        self._messages.clear()
        logger.info("Memory cleared")

    @property
    def count(self) -> int:
        """Number of messages in memory."""
        return len(self._messages)