"""WorkspaceAgent - the main AI orchestrator.

Coordinates the full pipeline:
User message -> Planner -> Router -> Executor -> LLM Summarizer -> Response

The LLM only reasons and summarizes.
Python (via MCP tools) does all deterministic work.
"""

import json
from typing import Any
from llm.ollama import OllamaClient
from llm.prompt_loader import PromptLoader
from mcp.client import MCPClient
from mcp.registry import ToolRegistry
from .planner import Planner
from .router import Router
from .executor import Executor
from .memory import Memory
from config import settings
from utils.logger import get_logger

logger = get_logger(__name__)


class WorkspaceAgent:
    """Main AI agent that orchestrates the full pipeline."""

    def __init__(
        self,
        llm: OllamaClient,
        registry: ToolRegistry,
        mcp_client: MCPClient,
    ) -> None:
        """Initialize agent with all pipeline components.

        Args:
            llm: OllamaClient instance.
            registry: Populated ToolRegistry.
            mcp_client: MCPClient for tool execution.
        """
        self._llm = llm
        self._mcp = mcp_client
        self._registry = registry

        self._planner = Planner(llm=llm, registry=registry)
        self._router = Router(registry=registry)
        self._executor = Executor(mcp_client=mcp_client)
        self._memory = Memory(
            max_messages=settings.MAX_MEMORY_MESSAGES
        )

        self._summarizer_prompt = PromptLoader.load("summarizer.md")

        logger.info(
            "WorkspaceAgent initialized with %d tools",
            len(registry.available_tools()),
        )

    def handle_message(self, user_message: str) -> dict[str, Any]:
        """Process a user message through the full pipeline.

        Args:
            user_message: The user's input text.

        Returns:
            Dict with 'response' (str), 'tool_used' (str or None),
            and 'tool_result' (dict or None).
        """
        logger.info("Handling message: %s", user_message[:100])

        # Add to memory
        self._memory.add("user", user_message)

        # Step 1: Plan
        plan = self._planner.plan(user_message)

        if not plan.needs_tool:
            # Direct response from LLM (no tool needed)
            response = plan.direct_response or (
                "I'm not sure how to help with that."
            )
            self._memory.add("assistant", response)
            return {
                "response": response,
                "tool_used": None,
                "tool_result": None,
            }

        # Step 2: Route
        tool_def = self._router.route(plan.tool_call)
        if tool_def is None:
            error_msg = (
                f"I tried to use tool '{plan.tool_call.tool_name}' "
                f"but it's not available."
            )
            self._memory.add("assistant", error_msg)
            return {
                "response": error_msg,
                "tool_used": plan.tool_call.tool_name,
                "tool_result": None,
            }

        # Step 3: Execute
        result = self._executor.execute(plan.tool_call)

        if not result.success:
            error_msg = (
                f"Tool '{plan.tool_call.tool_name}' failed: "
                f"{result.error}"
            )
            self._memory.add("assistant", error_msg)
            return {
                "response": error_msg,
                "tool_used": plan.tool_call.tool_name,
                "tool_result": {"error": result.error},
            }

        # Step 4: Summarize with LLM
        response = self._summarize_result(
            tool_name=plan.tool_call.tool_name,
            result_data=result.data,
        )

        self._memory.add("assistant", response)

        return {
            "response": response,
            "tool_used": plan.tool_call.tool_name,
            "tool_result": result.data,
        }

    def _summarize_result(
        self,
        tool_name: str,
        result_data: Any,
    ) -> str:
        """Use LLM to summarize a tool result in natural language.

        Args:
            tool_name: Name of the tool that produced the result.
            result_data: The structured data from the tool.

        Returns:
            Natural language summary string.
        """
        # Convert result to compact string
        if isinstance(result_data, dict):
            result_str = json.dumps(
                result_data, indent=2, default=str
            )
        else:
            result_str = str(result_data)

        # Keep result compact (max 1500 chars) to save tokens
        if len(result_str) > 1500:
            result_str = result_str[:1500] + "\n... [truncated]"

        prompt = self._summarizer_prompt.replace(
            "{tool_name}", tool_name
        )
        prompt = prompt.replace("{result}", result_str)

        try:
            llm_response = self._llm.chat(prompt=prompt)
            if llm_response.success:
                return llm_response.message.strip()
            else:
                return (
                    f"Tool '{tool_name}' completed. "
                    f"Result: {result_str[:500]}"
                )
        except Exception as e:
            logger.error("Summarization failed: %s", str(e))
            return (
                f"Tool '{tool_name}' completed. "
                f"Result: {result_str[:500]}"
            )

    def clear_memory(self) -> None:
        """Clear conversation memory."""
        self._memory.clear()

    @property
    def tools(self) -> list[str]:
        """List available tool names."""
        return self._registry.available_tools()
