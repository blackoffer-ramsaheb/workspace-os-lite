"""MCP Client - the interface for tool execution.

Provides a clean API for the agent to discover and invoke tools.
"""

from typing import Any
from .registry import ToolRegistry
from .tool_manager import ToolManager
from .tool_result import ToolResult
from utils.logger import get_logger

logger = get_logger(__name__)


class MCPClient:
    """Client for the Model Context Protocol tool system."""

    def __init__(self, registry: ToolRegistry) -> None:
        """Initialize with an existing tool registry.

        Args:
            registry: A populated ToolRegistry instance.
        """
        self._registry = registry
        self._manager = ToolManager()

    def call_tool(
        self,
        tool_name: str,
        parameters: dict[str, Any] | None = None,
    ) -> ToolResult:
        """Look up and execute a tool by name.

        Args:
            tool_name: The registered tool name.
            parameters: Keyword arguments for the tool handler.

        Returns:
            ToolResult with execution outcome.
        """
        params = parameters or {}
        tool = self._registry.get(tool_name)

        if tool is None:
            logger.warning("Tool not found: %s", tool_name)
            return ToolResult(
                success=False,
                tool=tool_name,
                error=f"Tool '{tool_name}' is not registered.",
            )

        return self._manager.execute(tool, **params)

    def list_tools(self) -> list[str]:
        """Return names of all registered tools."""
        return self._registry.available_tools()

    def list_tools_for_llm(self) -> str:
        """Return formatted tool list for LLM prompts."""
        return self._registry.list_tools_for_llm()