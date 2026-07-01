# WorkspaceOS Lite — Setup Guide

## Prerequisites

- **Python 3.10+**
- **Ollama** installed and running
- **8 GB RAM** minimum (runs on normal laptops, no GPU needed)

## Installation

### 1. Clone the repository

```bash
git clone <repo-url>
cd workspace-os-lite
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
venv\Scripts\activate    # Windows
# source venv/bin/activate  # macOS/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
copy .env.example .env
```

Edit `.env` if needed (defaults work for most setups):

```
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:3b
```

### 5. Install and start Ollama

Download from [ollama.com](https://ollama.com) then:

```bash
ollama serve
```

### 6. Pull the recommended model

```bash
ollama pull qwen2.5:3b
```

### 7. Run the application

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

## Project Structure

```
workspace-os-lite/
├── app.py              # Main entry point — wires everything together
├── config.py           # Settings from environment variables
├── requirements.txt    # Python dependencies
├── agent/              # AI agent pipeline
│   ├── agent.py        # Main orchestrator
│   ├── planner.py      # LLM-powered planning
│   ├── router.py       # Tool call validation
│   ├── executor.py     # Tool execution via MCP
│   └── memory.py       # Conversation memory
├── llm/                # Ollama LLM client
│   ├── ollama.py       # HTTP client for Ollama API
│   ├── prompt_loader.py # Load prompt templates
│   └── exceptions.py   # Custom exceptions
├── mcp/                # Model Context Protocol
│   ├── registry.py     # Tool registration
│   ├── client.py       # Tool execution client
│   └── servers/        # Tool implementations
├── services/           # Business logic services
├── ui/                 # Streamlit UI components
├── prompts/            # LLM prompt templates
├── workspace/          # User workspace (sandboxed)
├── data/               # App data (SQLite, history)
└── tests/              # Test suite
```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Ollama is not running" | Run `ollama serve` in a terminal |
| Model not found | Run `ollama pull qwen2.5:3b` |
| Import errors | Run `pip install -r requirements.txt` |
| Permission error | Ensure workspace/ directory is writable |
