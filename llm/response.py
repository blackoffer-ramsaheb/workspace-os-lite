"""
Standard LLM response model.
"""

from dataclasses import dataclass


@dataclass
class LLMResponse:
    """
    Standard response returned from Ollama.
    """

    success: bool
    message: str
    model: str
    tokens: int = 0