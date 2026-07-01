"""Data models for the WorkspaceOS Lite pipeline.

Centralizes all dataclasses used across the agent pipeline:
ToolCall, PlanResult, ToolResult, and ChatMessage.
"""

from dataclasses import dataclass, field
from typing import Any
from datetime import datetime


@dataclass
class ToolCall:
    """Represents a planned tool invocation."""
    tool_name: str
    parameters: dict[str, Any] = field(default_factory=dict)


@dataclass
class PlanResult:
    """Result of the planning phase.

    Either needs_tool is True with a valid tool_call,
    or needs_tool is False with a direct_response.
    """
    needs_tool: bool
    tool_call: ToolCall | None = None
    direct_response: str | None = None


@dataclass
class ToolResult:
    """Result returned from tool execution."""
    success: bool
    data: Any = None
    error: str | None = None


@dataclass
class ChatMessage:
    """A single message in conversation history."""
    role: str  # 'user', 'assistant', 'system'
    content: str
    timestamp: str = field(
        default_factory=lambda: datetime.now().isoformat()
    )
