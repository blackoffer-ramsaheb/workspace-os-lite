"""Task executor for the agent pipeline.

Executes tool calls through the MCP client and returns structured results.
"""

from mcp.client import MCPClient
from mcp.tool_result import ToolResult
from models.schemas import ToolCall
from utils.logger import get_logger

logger = get_logger(__name__)


class Executor:
    """Executes tool calls via the MCP client."""

    def __init__(self, mcp_client: MCPClient) -> None:
        """Initialize with MCP client.

        Args:
            mcp_client: The MCP client for tool invocation.
        """
        self._mcp = mcp_client

    def execute(self, tool_call: ToolCall) -> ToolResult:
        """Execute a tool call and return the result.

        Args:
            tool_call: The tool call to execute.

        Returns:
            ToolResult with success/failure and data/error.
        """
        logger.info(
            "Executing: %s(%s)",
            tool_call.tool_name,
            tool_call.parameters,
        )

        try:
            result = self._mcp.call_tool(
                tool_name=tool_call.tool_name,
                parameters=tool_call.parameters,
            )
            return result

        except Exception as e:
            logger.error("Execution failed: %s", str(e))
            return ToolResult(
                success=False,
                tool=tool_call.tool_name,
                error=f"Execution error: {str(e)}",
            )
