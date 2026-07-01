"""Terminal MCP server.

Provides safe, whitelisted command execution within the workspace.
Only a small set of read-only commands are allowed.
No arbitrary command execution is permitted.
"""

import subprocess
from typing import Any
from pathlib import Path
from config import settings
from utils.logger import get_logger

logger = get_logger(__name__)

# Whitelisted commands — read-only, safe operations
_ALLOWED_COMMANDS: dict[str, list[str]] = {
    "dir": ["cmd", "/c", "dir"],
    "tree": ["cmd", "/c", "tree", "/F"],
    "type": ["cmd", "/c", "type"],
    "find": ["cmd", "/c", "find"],
    "where": ["cmd", "/c", "where"],
    "echo": ["cmd", "/c", "echo"],
    "date": ["cmd", "/c", "date", "/t"],
    "time": ["cmd", "/c", "time", "/t"],
    "hostname": ["cmd", "/c", "hostname"],
    "whoami": ["cmd", "/c", "whoami"],
    "systeminfo": ["cmd", "/c", "systeminfo"],
    "python_version": ["python", "--version"],
    "pip_list": ["pip", "list"],
}


def run_command(command: str) -> dict[str, Any]:
    """Execute a whitelisted command safely.

    Only pre-approved read-only commands are allowed.
    All execution is sandboxed to the workspace directory.

    Args:
        command: One of the whitelisted command names.

    Returns:
        Dict with command, output, and return_code.

    Raises:
        ValueError: If the command is not whitelisted.
    """
    command = command.strip().lower()

    if command not in _ALLOWED_COMMANDS:
        allowed = ", ".join(sorted(_ALLOWED_COMMANDS.keys()))
        raise ValueError(
            f"Command '{command}' is not allowed. "
            f"Whitelisted commands: {allowed}"
        )

    cmd_parts = _ALLOWED_COMMANDS[command]
    logger.info("Executing whitelisted command: %s", command)

    try:
        result = subprocess.run(
            cmd_parts,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(settings.WORKSPACE_DIR),
        )

        output = result.stdout.strip()
        if result.stderr:
            output += f"\n[stderr]: {result.stderr.strip()}"

        # Truncate long output
        if len(output) > 2000:
            output = output[:2000] + "\n... [truncated]"

        return {
            "command": command,
            "output": output,
            "return_code": result.returncode,
        }

    except subprocess.TimeoutExpired:
        logger.warning("Command timed out: %s", command)
        return {
            "command": command,
            "output": "Command timed out after 30 seconds.",
            "return_code": -1,
        }
    except Exception as e:
        logger.error("Command failed: %s — %s", command, str(e))
        raise


def list_commands() -> dict[str, Any]:
    """List all available whitelisted commands.

    Returns:
        Dict with commands list and count.
    """
    return {
        "commands": sorted(_ALLOWED_COMMANDS.keys()),
        "count": len(_ALLOWED_COMMANDS),
    }
