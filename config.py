"""Application configuration for WorkspaceOS Lite.

Loads settings from environment variables with sensible defaults.
Ensures required directories exist on import.
"""

from pathlib import Path

from dotenv import load_dotenv
import os

load_dotenv()


class Settings:
    """Application settings loaded from environment."""

    APP_NAME: str = "WorkspaceOS Lite"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = (
        "A Fully Local AI Workspace powered by Ollama and MCP"
    )

    # Paths
    ROOT_DIR: Path = Path(__file__).parent
    WORKSPACE_DIR: Path = ROOT_DIR / "workspace"
    DATA_DIR: Path = ROOT_DIR / "data"
    PROMPTS_DIR: Path = ROOT_DIR / "prompts"

    # Ollama
    OLLAMA_URL: str = os.getenv("OLLAMA_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "512"))
    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "120"))

    # Memory
    MAX_MEMORY_MESSAGES: int = int(os.getenv("MAX_MEMORY_MESSAGES", "10"))

    # Database
    DB_PATH: Path = DATA_DIR / "workspace.db"

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # Debug
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"


settings = Settings()

# Ensure required directories exist
for directory in [
    settings.WORKSPACE_DIR,
    settings.DATA_DIR,
    settings.WORKSPACE_DIR / "documents",
    settings.WORKSPACE_DIR / "datasets",
    settings.WORKSPACE_DIR / "reports",
    settings.WORKSPACE_DIR / "notes",
    settings.WORKSPACE_DIR / "temp",
]:
    directory.mkdir(parents=True, exist_ok=True)