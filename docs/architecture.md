# WorkspaceOS Lite — Architecture

## Overview

WorkspaceOS Lite is a fully local AI workspace that uses **Ollama** for LLM reasoning and the **Model Context Protocol (MCP)** for tool execution. The LLM never directly manipulates files, databases, or data — Python handles all deterministic work.

## Data Flow

```
User Message
    ↓
Streamlit Chat UI (ui/chat.py)
    ↓
WorkspaceAgent (agent/agent.py)
    ↓
Planner (agent/planner.py) ← LLM decides: tool or direct response?
    ↓
Router (agent/router.py) ← validates tool exists in registry
    ↓
Executor (agent/executor.py) ← delegates to MCP Client
    ↓
MCP Client (mcp/client.py) ← calls tool handler
    ↓
Tool Registry (mcp/registry.py) ← maps name → handler function
    ↓
Python Service (services/*.py or mcp/servers/*.py)
    ↓
Structured Result (dict)
    ↓
LLM Summarizer ← converts result to natural language
    ↓
Chat UI ← displays response with tool badge
```

## Key Components

| Component | Location | Responsibility |
|-----------|----------|----------------|
| **Config** | `config.py` | Environment settings, paths |
| **LLM Client** | `llm/ollama.py` | HTTP calls to Ollama API |
| **Prompt Loader** | `llm/prompt_loader.py` | Load prompt templates |
| **Tool Registry** | `mcp/registry.py` | Register and discover tools |
| **MCP Client** | `mcp/client.py` | Execute tools safely |
| **Planner** | `agent/planner.py` | LLM-powered action planning |
| **Router** | `agent/router.py` | Validate tool calls |
| **Executor** | `agent/executor.py` | Run tools via MCP |
| **Memory** | `agent/memory.py` | Sliding-window chat history |
| **Agent** | `agent/agent.py` | Main orchestrator |
| **Chat UI** | `ui/chat.py` | Streamlit chat interface |
| **Sidebar** | `ui/sidebar.py` | Status and tool list |

## Registered Tools

| Tool | Handler | Description |
|------|---------|-------------|
| `calculate` | `mcp.servers.calculator.evaluate` | Safe math evaluation |
| `read_file` | `mcp.servers.filesystem.read_file` | Read workspace files |
| `write_file` | `mcp.servers.filesystem.write_file` | Write workspace files |
| `list_files` | `mcp.servers.filesystem.list_files` | List directory contents |
| `read_csv` | `services.csv_service.read_csv_summary` | CSV summary stats |
| `query_csv` | `services.csv_service.query_csv` | CSV column operations |
| `read_pdf` | `services.pdf_service.read_pdf` | Extract PDF text |
| `search_pdf` | `services.pdf_service.search_pdf` | Search PDF content |
| `create_note` | `services.database_service.NoteManager` | Create note |
| `list_notes` | `services.database_service.NoteManager` | List all notes |
| `get_note` | `services.database_service.NoteManager` | Get note by ID |
| `search_notes` | `services.database_service.NoteManager` | Search notes |
| `delete_note` | `services.database_service.NoteManager` | Delete note |
| `generate_report` | `services.report_service.generate_report` | Generate report |
| `search_workspace` | `services.search_service.search_workspace` | Search files |
| `run_command` | `mcp.servers.terminal.run_command` | Whitelisted commands |

## Security

- All file paths sanitized via `utils/sanitizer.py`
- Directory traversal blocked
- Terminal commands whitelisted (read-only)
- SQLite parameterized queries (no SQL injection)
- Workspace sandboxed to `workspace/` directory
