"""
Ollama REST API wrapper.
"""

import requests

from config import settings
from utils.logger import get_logger

from .exceptions import (
    OllamaConnectionError,
    OllamaGenerationError,
)

from .response import LLMResponse


logger = get_logger(__name__)


class OllamaClient:
    """
    Simple Ollama client.
    """

    def __init__(
        self,
        model: str | None = None,
    ):

        self.model = model or settings.OLLAMA_MODEL

        self.url = f"{settings.OLLAMA_URL}/api/generate"

    def chat(
        self,
        prompt: str,
        system: str = "",
    ) -> LLMResponse:
        """
        Generate response from Ollama.
        """

        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system,
            "stream": False,
        }

        try:

            response = requests.post(
                self.url,
                json=payload,
                timeout=120,
            )

            response.raise_for_status()

            data = response.json()

            return LLMResponse(
                success=True,
                message=data.get("response", ""),
                model=self.model,
                tokens=data.get("eval_count", 0),
            )

        except requests.exceptions.ConnectionError as e:
            raise OllamaConnectionError(
                "Cannot connect to Ollama."
            ) from e

        except Exception as e:
            raise OllamaGenerationError(
                str(e)
            ) from e

    def health(self) -> bool:
        """
        Check if Ollama server is running.
        """

        try:

            response = requests.get(
                f"{settings.OLLAMA_URL}/api/tags",
                timeout=5,
            )

            return response.status_code == 200

        except Exception:
            return False