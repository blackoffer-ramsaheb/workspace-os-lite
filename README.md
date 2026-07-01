# 🧠 WorkspaceOS Lite

A Fully Local AI Agent Workspace powered by **Ollama** and a **Model Context Protocol (MCP)** tool execution framework. 

Optimized to run comfortably on entry-level hardware (8 GB RAM, standard laptop CPUs, no dedicated GPU required) using local, lightweight LLMs like `qwen2.5:3b`.

---

## 🏛️ Core Architectural Principles

1. **Non-Deterministic LLM Role**: The LLM is strictly responsible for reasoning, planning, semantic mapping, and summarization.
2. **Deterministic Python Execution**: Python handles all mathematical calculations, file manipulations, structured data analysis, database transactions, and OS interfaces. The LLM never performs deterministic calculations.
3. **Data Privacy First**: All data processing is strictly local. No files, logs, or prompt histories are transmitted to external servers.
4. **Memory & Context Bounded**: Designed with streaming parsers and sliding memory buffers to strictly fit within small model context windows.

---

## 🛠️ Feature Set

WorkspaceOS Lite exposes **18 registered developer tools** through a unified local MCP Tool Registry:

*   **🧮 Math Engine**: Safe mathematical expression evaluation using Python's Abstract Syntax Trees (AST).
*   **📂 Sandboxed Filesystem**: Read, write, and list operations restricted strictly to the workspace folder.
*   **📊 CSV & Excel Analytics**: Schema inspection, column aggregation (`sum`, `mean`, `max`, `min`, `count`), sorting, and row filtering of `.csv`, `.xlsx`, and `.xls` files.
*   **📄 Document Intelligence**: Text extraction and keyword searching (with windowed text snippets) across `.pdf` and `.docx` files.
*   **📝 SQLite Notes Database**: Local persistent database with full CRUD capabilities (create, list, retrieve, search, delete notes) using SQLite.
*   **📈 Report Generation**: Automated document compiler that saves generated summaries in TXT or Word (.docx) formats.
*   **🔍 Workspace Search**: Case-insensitive directory-wide search (similar to `grep`) across text files.
*   **💻 Safe Shell Interpreter**: Whitelisted, read-only system command console with a timeout limit.

---

## 🔒 Security Sandbox

*   **Path Traversal Prevention**: Every filesystem tool resolves relative paths through a sanitizer (`utils/sanitizer.py`) that checks for boundary escapes. Traversal attempts (e.g., `../../etc/passwd`) are blocked with a `ValueError`.
*   **Parameterized SQL Queries**: All database queries are fully parameterized, protecting the note database from SQL Injection attacks.
*   **Command Whitelisting**: System command execution is governed by a strict dictionary of allowed read-only commands (e.g. `dir`, `tree`, `hostname`, `pip_list`). Arbitrary scripts or write commands are blocked.

---

## 📂 Project Structure

```
workspace-os-lite/
├── app.py              # Application entry point & tool wiring
├── config.py           # Unified settings and environment loader
├── requirements.txt    # Optimized dependencies list
├── .env.example        # Environment variables template
├── agent/              # AI Agent Pipeline
│   ├── agent.py        # Pipeline orchestrator
│   ├── planner.py      # LLM action planner & JSON tool call extractor
│   ├── router.py       # Registry tool validation
│   ├── executor.py     # Tool invocation engine
│   └── memory.py       # Bounded sliding memory queue
├── mcp/                # Model Context Protocol Layer
│   ├── client.py       # Client dispatcher
│   ├── registry.py     # Tool registry schema mapper
│   ├── tool_manager.py # Tool executor callback wrapper
│   ├── tool_result.py  # Structured tool result model
│   └── servers/        # System servers
│       ├── calculator.py
│       ├── filesystem.py
│       └── terminal.py
├── services/           # Computational Services
│   ├── csv_service.py      # CSV/Excel analytics engine
│   ├── database_service.py # Notes SQLite database manager
│   ├── docx_service.py     # DOCX word processor reader
│   ├── markdown_service.py # Markdown parser
│   ├── pdf_service.py      # PyPDF text extraction
│   ├── report_service.py   # Report compiler
│   └── search_service.py   # Workspace text search engine
├── models/             # Shared Schemas & Dataclasses
├── prompts/            # Markdown-based LLM System & Plan Templates
├── ui/                 # Streamlit UI Components
├── workspace/          # Sandboxed user file folder
└── tests/              # Test Suites
    ├── smoke_test.py
    └── full_e2e_test.py    # Complete 78-assertion E2E integration tests
```

---

## ⚡ Setup & Installation

### 1. Prerequisites
- **Python 3.10 or 3.11** installed.
- **Ollama** installed. Download it from [ollama.com](https://ollama.com).

### 2. Clone and Setup Environment
Clone this repository to your local machine and set up a virtual environment:
```bash
git clone <repository_url>
cd workspace-os-lite

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
Install the lightweight requirements optimized for memory footprint:
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy the template `.env.example` file to `.env`:
```bash
copy .env.example .env   # On Windows
cp .env.example .env     # On macOS/Linux
```
Configure your environment if needed (the defaults are pre-configured to work with a local Ollama instance):
```env
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:3b
MAX_MEMORY_MESSAGES=10
```

### 5. Start Ollama and Pull Model
Start the Ollama server in your background console:
```bash
ollama serve
```
Then, pull the recommended model:
```bash
ollama pull qwen2.5:3b
```

---

## 🚀 Running the Application

To start the Streamlit interactive dashboard:
```bash
streamlit run app.py
```
This will spin up the local server and open your default browser at **`http://localhost:8501`**.

---

## 🧪 Testing

We have built a comprehensive end-to-end integration test suite containing **78 checks** that automatically verify imports, tool calculations, CSV/Excel loading, database note management, PDF search extraction, path traversal blockers, and live Ollama agent loop calls.

To run the full test suite:
```bash
python tests/full_e2e_test.py
```
All tests should pass showing a successful result:
```
============================================================
RESULTS
============================================================
  Total:  78
  Passed: 78 ✅
  Failed: 0 ❌

  🎉 ALL TESTS PASSED — PROJECT IS FULLY OPERATIONAL! 🎉
============================================================
```