"""Tool router for the agent pipeline.

Validates that planned tool calls reference registered tools
and resolves them to their definitions.
"""

from mcp.registry import ToolRegistry, ToolDefinition
from models.schemas import ToolCall
from utils.logger import get_logger

logger = get_logger(__name__)


class Router:
    """Routes tool calls to their registered handlers."""

    def __init__(self, registry: ToolRegistry) -> None:
        """Initialize with tool registry.

        Args:
            registry: The tool registry containing all available tools.
        """
        self._registry = registry

    def route(self, tool_call: ToolCall) -> ToolDefinition | None:
        """Validate and resolve a tool call to its definition.

        Args:
            tool_call: The planned tool call from the Planner.

        Returns:
            The ToolDefinition if found, or None.
        """
        tool = self._registry.get(tool_call.tool_name)

        if tool is None:
            logger.warning(
                "Route failed: tool '%s' not found. Available: %s",
                tool_call.tool_name,
                self._registry.available_tools(),
            )
            return None

        logger.info(
            "Routed '%s' -> handler %s",
            tool_call.tool_name,
            tool.handler.__name__,
        )
        return tool