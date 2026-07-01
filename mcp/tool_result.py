"""Standard tool result model for MCP."""

from dataclasses import dataclass
from typing import Any


@dataclass
class ToolResult:
    """Result returned from an MCP tool execution."""
    success: bool
    data: Any = None
    error: str | None = None
    tool: str = ""