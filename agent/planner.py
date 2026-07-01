"""LLM-powered task planner.

Analyzes user messages and decides whether a tool is needed,
and if so, which tool with what parameters.
"""

import json
import re
from typing import Any
from llm.ollama import OllamaClient
from llm.prompt_loader import PromptLoader
from mcp.registry import ToolRegistry
from models.schemas import ToolCall, PlanResult
from utils.logger import get_logger

logger = get_logger(__name__)


class Planner:
    """Decides what action to take for a user message."""

    def __init__(
        self,
        llm: OllamaClient,
        registry: ToolRegistry,
    ) -> None:
        """Initialize the planner.

        Args:
            llm: OllamaClient for LLM calls.
            registry: ToolRegistry with available tools.
        """
        self._llm = llm
        self._registry = registry
        self._system_prompt = PromptLoader.load("system.md")
        self._planner_prompt = PromptLoader.load("planner.md")

    def plan(self, user_message: str) -> PlanResult:
        """Analyze user message and create an execution plan.

        Args:
            user_message: The user's input text.

        Returns:
            PlanResult indicating tool call or direct response.
        """
        # Fast-path check for simple greetings to save latency and prevent tool hallucinations
        cleaned_msg = user_message.strip().lower().rstrip("?.!")
        greetings = {
            "hello", "hi", "hey", "hola", "greetings", "good morning", 
            "good afternoon", "how are you", "how's it going", "howdy"
        }
        if cleaned_msg in greetings or "hello!" in cleaned_msg or "hi!" in cleaned_msg:
            logger.info("Planner: Direct conversational greeting bypass activated")
            return PlanResult(
                needs_tool=False,
                direct_response="Hello! I am WorkspaceOS, your local AI assistant. How can I help you with your workspace files, notes, or tasks today?"
            )

        tools_text = self._registry.list_tools_for_llm()

        # Build the planner prompt
        prompt = self._planner_prompt.replace(
            "{user_message}", user_message
        )
        prompt = prompt.replace("{tools}", tools_text)

        system = self._system_prompt.replace("{tools}", tools_text)

        logger.info("Planning for: %s", user_message[:100])

        try:
            response = self._llm.chat(prompt=prompt, system=system)

            if not response.success:
                return PlanResult(
                    needs_tool=False,
                    direct_response=(
                        "I'm having trouble processing that request. "
                        "Please try again."
                    ),
                )

            return self._parse_response(response.message)

        except Exception as e:
            logger.error("Planning failed: %s", str(e))
            return PlanResult(
                needs_tool=False,
                direct_response=f"I encountered an error: {str(e)}",
            )

    def _parse_response(self, text: str) -> PlanResult:
        """Parse LLM response to extract tool call or direct response.

        The LLM should output a JSON block when a tool is needed:
        {"tool_name": "...", "parameters": {...}}

        Args:
            text: Raw LLM response text.

        Returns:
            PlanResult with tool_call or direct_response.
        """
        json_data = self._extract_json(text)

        if json_data and "tool_name" in json_data:
            tool_name = json_data["tool_name"]
            parameters = json_data.get("parameters", {})

            # Validate tool exists
            if self._registry.has(tool_name):
                logger.info(
                    "Plan: use tool '%s' with %s",
                    tool_name,
                    parameters,
                )
                return PlanResult(
                    needs_tool=True,
                    tool_call=ToolCall(
                        tool_name=tool_name,
                        parameters=parameters,
                    ),
                )
            else:
                logger.warning(
                    "LLM suggested unknown tool: %s", tool_name
                )
                available = ", ".join(
                    self._registry.available_tools()
                )
                return PlanResult(
                    needs_tool=False,
                    direct_response=(
                        f"I tried to use tool '{tool_name}' but "
                        f"it's not available. "
                        f"Available tools: {available}"
                    ),
                )

        # No tool call found — treat as direct response
        logger.info("Plan: direct response (no tool needed)")
        return PlanResult(
            needs_tool=False,
            direct_response=text.strip(),
        )

    def _extract_json(self, text: str) -> dict[str, Any] | None:
        """Extract a JSON object from LLM output.

        Handles JSON wrapped in markdown code fences.

        Args:
            text: Raw text possibly containing JSON.

        Returns:
            Parsed dict or None if no valid JSON found.
        """
        # Pattern 1: JSON in code fence
        fence_pattern = r'```(?:json)?\s*\n?(.+?)\n?```'
        fence_match = re.search(fence_pattern, text, re.DOTALL)
        if fence_match:
            try:
                return json.loads(fence_match.group(1).strip())
            except json.JSONDecodeError:
                pass

        # Pattern 2: Raw JSON object in text
        brace_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
        brace_match = re.search(brace_pattern, text)
        if brace_match:
            try:
                return json.loads(brace_match.group(0))
            except json.JSONDecodeError:
                pass

        return None