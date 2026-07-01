"""Tool Registry for MCP.

Maintains a registry of all available tools with their
definitions, handlers, and parameter descriptions.
"""

from dataclasses import dataclass, field
from typing import Any, Callable
from utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ToolDefinition:
    """Complete definition of a registered tool."""
    name: str
    description: str
    handler: Callable[..., dict[str, Any]]
    parameters: dict[str, str] = field(default_factory=dict)  # param_name -> description


class ToolRegistry:
    """Registry of all available MCP tools."""

    def __init__(self) -> None:
        self._tools: dict[str, ToolDefinition] = {}

    def register(
        self,
        name: str,
        description: str,
        handler: Callable[..., dict[str, Any]],
        parameters: dict[str, str] | None = None,
    ) -> None:
        """Register a tool with the registry.

        Args:
            name: Unique tool name.
            description: What the tool does (shown to LLM).
            handler: Callable that executes the tool logic.
            parameters: Dict mapping parameter names to descriptions.
        """
        self._tools[name] = ToolDefinition(
            name=name,
            description=description,
            handler=handler,
            parameters=parameters or {},
        )
        logger.info("Registered tool: %s", name)

    def get(self, name: str) -> ToolDefinition | None:
        """Get a tool definition by name."""
        return self._tools.get(name)

    def has(self, name: str) -> bool:
        """Check if a tool exists."""
        return name in self._tools

    def available_tools(self) -> list[str]:
        """Return list of registered tool names."""
        return list(self._tools.keys())

    def list_tools_for_llm(self) -> str:
        """Build a compact tool listing string for inclusion in LLM prompts.

        Returns a formatted string like:
            - calculate(expression): Evaluate a math expression.
            - read_file(file_path): Read a text file from workspace.
        """
        lines = []
        for tool in self._tools.values():
            params = ", ".join(tool.parameters.keys())
            lines.append(f"- {tool.name}({params}): {tool.description}")
        return "\n".join(lines)