"""Tool execution manager for MCP.

Executes tools safely with error handling and logging.
"""

from typing import Any
from .tool_result import ToolResult
from .registry import ToolDefinition
from utils.logger import get_logger

logger = get_logger(__name__)


class ToolManager:
    """Manages safe execution of registered tools."""

    def execute(
        self,
        tool: ToolDefinition | None,
        **kwargs: Any,
    ) -> ToolResult:
        """Execute a tool safely.

        Args:
            tool: The tool definition to execute.
            **kwargs: Parameters to pass to the tool handler.

        Returns:
            ToolResult with success/failure and data/error.
        """
        if tool is None:
            return ToolResult(
                success=False,
                tool="unknown",
                error="Tool not found in registry.",
            )

        logger.info("Executing tool: %s with params: %s", tool.name, kwargs)

        try:
            result = tool.handler(**kwargs)
            logger.info("Tool %s completed successfully", tool.name)
            return ToolResult(
                success=True,
                tool=tool.name,
                data=result,
            )
        except Exception as e:
            logger.error("Tool %s failed: %s", tool.name, str(e))
            return ToolResult(
                success=False,
                tool=tool.name,
                error=str(e),
            )