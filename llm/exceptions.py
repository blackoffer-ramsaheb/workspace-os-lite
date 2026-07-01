"""Custom exceptions for the LLM module."""


class OllamaConnectionError(Exception):
    """Raised when Ollama server cannot be reached."""


class OllamaGenerationError(Exception):
    """Raised when LLM generation fails."""
