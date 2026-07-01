"""
WorkspaceOS Lite — COMPREHENSIVE END-TO-END TEST SUITE
Tests every tool, the full agent pipeline, and LLM integration.
"""
import sys
import os
import time
import json

# Fix Windows console encoding
if sys.platform == "win32":
    os.environ["PYTHONIOENCODING"] = "utf-8"
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, '.')

passed = 0
failed = 0
errors = []

def test(name, fn):
    global passed, failed
    try:
        fn()
        print(f"  ✅ {name}")
        passed += 1
    except Exception as e:
        print(f"  ❌ {name} → {e}")
        failed += 1
        errors.append((name, str(e)))


# ================================================================
print("=" * 60)
print("PHASE 1: IMPORT VERIFICATION")
print("=" * 60)

test("Import utils.logger", lambda: __import__("utils.logger", fromlist=["get_logger"]))
test("Import utils.sanitizer", lambda: __import__("utils.sanitizer", fromlist=["sanitize_path"]))
test("Import utils.constants", lambda: __import__("utils.constants", fromlist=["SUPPORTED_DOCUMENTS"]))
test("Import utils.validators", lambda: __import__("utils.validators", fromlist=["is_document"]))
test("Import utils.file_utils", lambda: __import__("utils.file_utils", fromlist=["ensure_directory"]))
test("Import models.schemas", lambda: __import__("models.schemas", fromlist=["ToolCall"]))
test("Import config", lambda: __import__("config", fromlist=["settings"]))
test("Import llm.exceptions", lambda: __import__("llm.exceptions", fromlist=["OllamaConnectionError"]))
test("Import llm.response", lambda: __import__("llm.response", fromlist=["LLMResponse"]))
test("Import llm.ollama", lambda: __import__("llm.ollama", fromlist=["OllamaClient"]))
test("Import llm.prompt_loader", lambda: __import__("llm.prompt_loader", fromlist=["PromptLoader"]))
test("Import mcp.registry", lambda: __import__("mcp.registry", fromlist=["ToolRegistry"]))
test("Import mcp.tool_result", lambda: __import__("mcp.tool_result", fromlist=["ToolResult"]))
test("Import mcp.tool_manager", lambda: __import__("mcp.tool_manager", fromlist=["ToolManager"]))
test("Import mcp.client", lambda: __import__("mcp.client", fromlist=["MCPClient"]))
test("Import mcp.servers.calculator", lambda: __import__("mcp.servers.calculator", fromlist=["evaluate"]))
test("Import mcp.servers.filesystem", lambda: __import__("mcp.servers.filesystem", fromlist=["read_file"]))
test("Import mcp.servers.terminal", lambda: __import__("mcp.servers.terminal", fromlist=["run_command"]))
test("Import mcp.servers.sqlite", lambda: __import__("mcp.servers.sqlite", fromlist=["create_note"]))
test("Import mcp.servers.reports", lambda: __import__("mcp.servers.reports", fromlist=["generate_report"]))
test("Import services.csv_service", lambda: __import__("services.csv_service", fromlist=["read_csv_summary"]))
test("Import services.pdf_service", lambda: __import__("services.pdf_service", fromlist=["read_pdf"]))
test("Import services.database_service", lambda: __import__("services.database_service", fromlist=["NoteManager"]))
test("Import services.report_service", lambda: __import__("services.report_service", fromlist=["generate_report"]))
test("Import services.docx_service", lambda: __import__("services.docx_service", fromlist=["read_docx"]))
test("Import services.markdown_service", lambda: __import__("services.markdown_service", fromlist=["read_markdown"]))
test("Import services.search_service", lambda: __import__("services.search_service", fromlist=["search_workspace"]))
test("Import agent.planner", lambda: __import__("agent.planner", fromlist=["Planner"]))
test("Import agent.router", lambda: __import__("agent.router", fromlist=["Router"]))
test("Import agent.executor", lambda: __import__("agent.executor", fromlist=["Executor"]))
test("Import agent.memory", lambda: __import__("agent.memory", fromlist=["Memory"]))
test("Import agent.agent", lambda: __import__("agent.agent", fromlist=["WorkspaceAgent"]))
test("Import ui.chat", lambda: __import__("ui.chat", fromlist=["render_chat"]))
test("Import ui.sidebar", lambda: __import__("ui.sidebar", fromlist=["render_sidebar"]))
test("Import ui.tool_log", lambda: __import__("ui.tool_log", fromlist=["render_tool_log"]))
test("Import ui.home", lambda: __import__("ui.home", fromlist=["render_home"]))
test("Import ui.history", lambda: __import__("ui.history", fromlist=["save_history"]))

# ================================================================
print()
print("=" * 60)
print("PHASE 2: TOOL EXECUTION (ALL 18 TOOLS)")
print("=" * 60)

from mcp.servers.calculator import evaluate
from mcp.servers.filesystem import read_file, write_file, list_files
from mcp.servers.terminal import run_command, list_commands
from services.csv_service import read_csv_summary, query_csv
from services.pdf_service import read_pdf, search_pdf
from services.database_service import NoteManager
from services.report_service import generate_report
from services.docx_service import read_docx
from services.markdown_service import read_markdown
from services.search_service import search_workspace
from config import settings

# --- Tool 1: calculate ---
def test_calculate():
    r = evaluate("(100 + 50) * 2 - 25")
    assert r["result"] == 275, f"Expected 275, got {r['result']}"
test("Tool 01 calculate: (100+50)*2-25=275", test_calculate)

def test_calculate_float():
    r = evaluate("3.14 * 2")
    assert abs(r["result"] - 6.28) < 0.001
test("Tool 01 calculate: 3.14*2=6.28", test_calculate_float)

def test_calculate_power():
    r = evaluate("2 ** 20")
    assert r["result"] == 1048576
test("Tool 01 calculate: 2^20=1048576", test_calculate_power)

# --- Tool 2: list_files ---
def test_list_files():
    r = list_files(".")
    assert r["count"] >= 5, f"Expected >=5 items, got {r['count']}"
    assert any("datasets" in str(i) for i in r["files"])
test("Tool 02 list_files: workspace root", test_list_files)

def test_list_files_datasets():
    r = list_files("datasets")
    assert r["count"] >= 1
    assert any("Global_Superstore2" in str(i) for i in r["files"])
test("Tool 02 list_files: datasets/", test_list_files_datasets)

# --- Tool 3: write_file ---
def test_write_file():
    r = write_file("temp/integration_test.txt", "WorkspaceOS Integration Test\nLine 2\nLine 3")
    assert r["status"] in ("created", "updated")
test("Tool 03 write_file: create temp/integration_test.txt", test_write_file)

# --- Tool 4: read_file ---
def test_read_file():
    r = read_file("temp/integration_test.txt")
    assert "WorkspaceOS Integration Test" in r["content"]
    assert "Line 3" in r["content"]
test("Tool 04 read_file: read back temp/integration_test.txt", test_read_file)

# --- Tool 5: read_csv (Excel) ---
def test_read_csv_xlsx():
    r = read_csv_summary("datasets/Global_Superstore2.xlsx")
    assert r["row_count"] > 0, "No rows found"
    assert len(r["columns"]) > 0, "No columns found"
    assert len(r["head"]) == 5, "Head should have 5 rows"
    print(f"       → {r['row_count']} rows, {len(r['columns'])} columns: {r['columns'][:5]}...")
test("Tool 05 read_csv: Excel Global_Superstore2.xlsx", test_read_csv_xlsx)

# --- Tool 6: query_csv (Excel) ---
def test_query_csv_count():
    r = query_csv("datasets/Global_Superstore2.xlsx", r["columns"][0] if "r" in dir() else "Row ID", "count")
    assert r["result"]
test_cols = None
def test_query_csv_get_cols():
    global test_cols
    r = read_csv_summary("datasets/Global_Superstore2.xlsx")
    test_cols = r["columns"]
test_query_csv_get_cols()

def test_query_csv_count2():
    r = query_csv("datasets/Global_Superstore2.xlsx", test_cols[0], "count")
    assert int(r["result"]) > 0
test(f"Tool 06 query_csv: count on '{test_cols[0]}'", test_query_csv_count2)

# --- Tool 7: read_pdf (Offer Letter or fallback) ---
def test_read_pdf_offer():
    import os
    path = "documents/Ramsaheb Rajkumar Prasad -  Data Science - Offer Letter.docx.pdf"
    if not os.path.exists(os.path.join("workspace", path)):
        path = "notes/Artificial_General_Intelligence_Concept_State_of_t.pdf"
    r = read_pdf(path)
    assert r["total_pages"] > 0
    assert len(r["text"]) > 10
    print(f"       → {r['total_pages']} pages, {len(r['text'])} chars extracted")
test("Tool 07 read_pdf: PDF Ingestion", test_read_pdf_offer)

# --- Tool 8: read_pdf (AGI Paper) ---
def test_read_pdf_agi():
    r = read_pdf("notes/Artificial_General_Intelligence_Concept_State_of_t.pdf")
    assert r["total_pages"] > 0
    assert len(r["text"]) > 10
    print(f"       → {r['total_pages']} pages, {len(r['text'])} chars extracted")
test("Tool 08 read_pdf: AGI Paper PDF", test_read_pdf_agi)

# --- Tool 9: search_pdf ---
def test_search_pdf():
    r = search_pdf("notes/Artificial_General_Intelligence_Concept_State_of_t.pdf", "intelligence")
    assert r["total_matches"] > 0, "No matches for 'intelligence' in AGI paper"
    print(f"       → {r['total_matches']} matches found for 'intelligence'")
test("Tool 09 search_pdf: 'intelligence' in AGI paper", test_search_pdf)

# --- Tool 10: create_note ---
nm = NoteManager(db_path=settings.DB_PATH)
note_id = None
def test_create_note():
    global note_id
    r = nm.create_note("Integration Test Note", "Created during comprehensive testing")
    note_id = r["id"]
    assert r["status"] == "created"
test("Tool 10 create_note: 'Integration Test Note'", test_create_note)

# --- Tool 11: list_notes ---
def test_list_notes():
    r = nm.list_notes()
    assert r["count"] >= 1
    assert any("Integration Test" in str(n.get("title", "")) for n in r["notes"])
test("Tool 11 list_notes: verify note exists", test_list_notes)

# --- Tool 12: get_note ---
def test_get_note():
    r = nm.get_note(note_id)
    assert r["title"] == "Integration Test Note"
    assert "comprehensive testing" in r["content"]
test("Tool 12 get_note: retrieve by ID", test_get_note)

# --- Tool 13: search_notes ---
def test_search_notes():
    r = nm.search_notes("Integration")
    assert r["count"] >= 1
test("Tool 13 search_notes: search for 'Integration'", test_search_notes)

# --- Tool 14: delete_note ---
def test_delete_note():
    r = nm.delete_note(note_id)
    assert r["status"] == "deleted"
test("Tool 14 delete_note: remove test note", test_delete_note)

# --- Tool 15: generate_report (txt) ---
def test_report_txt():
    r = generate_report("E2E Test Report", "This is an end-to-end test report.", "txt")
    assert r["format"] == "txt"
test("Tool 15 generate_report: TXT format", test_report_txt)

# --- Tool 16: generate_report (docx) ---
def test_report_docx():
    r = generate_report("E2E Test DOCX Report", "End-to-end test in DOCX.", "docx")
    assert r["format"] == "docx"
test("Tool 16 generate_report: DOCX format", test_report_docx)

# --- Tool 17: search_workspace ---
def test_search_workspace():
    r = search_workspace("WorkspaceOS", "temp")
    assert r["total_matches"] >= 1
test("Tool 17 search_workspace: 'WorkspaceOS' in temp/", test_search_workspace)

# --- Tool 18: run_command ---
def test_run_command():
    r = run_command("python_version")
    assert r["return_code"] == 0
    assert "Python" in r["output"]
test("Tool 18 run_command: python_version", test_run_command)

def test_run_command_blocked():
    try:
        run_command("rm -rf /")
        assert False, "Should have raised ValueError"
    except ValueError:
        pass
test("Tool 18 run_command: BLOCKED illegal command", test_run_command_blocked)

# ================================================================
print()
print("=" * 60)
print("PHASE 3: SECURITY TESTS")
print("=" * 60)

from utils.sanitizer import sanitize_path, sanitize_filename, truncate_text

def test_path_traversal_1():
    try:
        sanitize_path("../../etc/passwd", settings.WORKSPACE_DIR)
        assert False
    except ValueError:
        pass
test("Path traversal: ../../etc/passwd BLOCKED", test_path_traversal_1)

def test_path_traversal_2():
    try:
        sanitize_path("../../../Windows/System32/config/SAM", settings.WORKSPACE_DIR)
        assert False
    except ValueError:
        pass
test("Path traversal: ../Windows/System32 BLOCKED", test_path_traversal_2)

def test_path_leading_slashes():
    p1 = sanitize_path("/notes/Artificial_General_Intelligence_Concept_State_of_t.pdf", settings.WORKSPACE_DIR)
    p2 = sanitize_path("\\notes\\Artificial_General_Intelligence_Concept_State_of_t.pdf", settings.WORKSPACE_DIR)
    assert p1.name == "Artificial_General_Intelligence_Concept_State_of_t.pdf"
    assert p2.name == "Artificial_General_Intelligence_Concept_State_of_t.pdf"
    assert p1.is_absolute()
test("Path sanitizer: handles leading slashes and backslashes correctly", test_path_leading_slashes)

def test_filename_sanitize():
    clean = sanitize_filename("test<>file|name.txt")
    assert "<" not in clean and ">" not in clean and "|" not in clean
test("Filename sanitizer: removes dangerous chars", test_filename_sanitize)

def test_truncation():
    text = "x" * 5000
    truncated = truncate_text(text, 100)
    assert len(truncated) < 200
    assert "[truncated]" in truncated
test("Text truncation: 5000→<200 chars", test_truncation)

# ================================================================
print()
print("=" * 60)
print("PHASE 4: MCP PIPELINE INTEGRATION")
print("=" * 60)

from mcp.registry import ToolRegistry
from mcp.client import MCPClient

def test_mcp_registry():
    reg = ToolRegistry()
    reg.register("test_tool", "A test tool", lambda x: {"echo": x}, {"x": "input"})
    assert reg.has("test_tool")
    assert not reg.has("fake_tool")
    assert "test_tool" in reg.available_tools()
    llm_text = reg.list_tools_for_llm()
    assert "test_tool(x)" in llm_text
test("MCP Registry: register, has, list, llm_text", test_mcp_registry)

def test_mcp_client_success():
    reg = ToolRegistry()
    reg.register("add", "add", lambda a, b: {"sum": int(a)+int(b)}, {"a": "x", "b": "y"})
    client = MCPClient(registry=reg)
    result = client.call_tool("add", {"a": "3", "b": "7"})
    assert result.success
    assert result.data["sum"] == 10
test("MCP Client: successful tool call", test_mcp_client_success)

def test_mcp_client_unknown():
    reg = ToolRegistry()
    client = MCPClient(registry=reg)
    result = client.call_tool("nonexistent", {})
    assert not result.success
    assert "not registered" in result.error
test("MCP Client: unknown tool returns error", test_mcp_client_unknown)

# ================================================================
print()
print("=" * 60)
print("PHASE 5: AGENT PIPELINE (MEMORY, PLANNER PARSING)")
print("=" * 60)

from agent.memory import Memory
from agent.planner import Planner

def test_memory():
    mem = Memory(max_messages=3)
    mem.add("user", "Hello")
    mem.add("assistant", "Hi!")
    mem.add("user", "How are you?")
    mem.add("assistant", "Good!")
    assert mem.count == 3  # max 3, oldest dropped
    text = mem.get_history_text()
    assert "How are you?" in text
    mem.clear()
    assert mem.count == 0
test("Memory: sliding window + clear", test_memory)

def test_planner_json_extraction():
    planner = Planner.__new__(Planner)
    # Test extracting JSON from code fence
    text1 = 'Sure!\n```json\n{"tool_name": "calculate", "parameters": {"expression": "2+2"}}\n```'
    result1 = planner._extract_json(text1)
    assert result1["tool_name"] == "calculate"
    assert result1["parameters"]["expression"] == "2+2"

    # Test extracting raw JSON
    text2 = 'I will use {"tool_name": "list_files", "parameters": {"directory": "."}}'
    result2 = planner._extract_json(text2)
    assert result2["tool_name"] == "list_files"

    # Test no JSON
    text3 = "Hello, how can I help you today?"
    result3 = planner._extract_json(text3)
    assert result3 is None
test("Planner: JSON extraction (fence, raw, none)", test_planner_json_extraction)

# ================================================================
print()
print("=" * 60)
print("PHASE 6: OLLAMA LLM INTEGRATION (LIVE)")
print("=" * 60)

from llm.ollama import OllamaClient

llm = OllamaClient(model=settings.OLLAMA_MODEL)

def test_ollama_health():
    assert llm.health(), "Ollama is not running!"
test("Ollama health check: CONNECTED", test_ollama_health)

def test_ollama_generate():
    response = llm.chat(prompt="Respond with ONLY the word 'HELLO' and nothing else.")
    assert response.success, f"LLM call failed: {response.error}"
    assert len(response.message.strip()) > 0
    print(f"       → LLM responded: '{response.message.strip()[:80]}'")
test("Ollama generate: simple prompt", test_ollama_generate)

# ================================================================
print()
print("=" * 60)
print("PHASE 7: FULL AGENT E2E (LLM → PLAN → ROUTE → EXECUTE)")
print("=" * 60)

from agent.agent import WorkspaceAgent
from mcp.registry import ToolRegistry as TR
from mcp.client import MCPClient as MC

def build_agent():
    """Build a fresh agent with all tools."""
    llm_client = OllamaClient(model=settings.OLLAMA_MODEL)
    registry = TR()
    # Register core tools
    registry.register("calculate", "Evaluate a math expression", evaluate, {"expression": "Math expression"})
    registry.register("list_files", "List files in workspace directory", list_files, {"directory": "Dir path"})
    registry.register("read_file", "Read a text file", read_file, {"file_path": "File path"})
    registry.register("read_csv", "Get summary of CSV or Excel file", read_csv_summary, {"file_path": "File path"})
    mcp_client = MC(registry=registry)
    return WorkspaceAgent(llm=llm_client, registry=registry, mcp_client=mcp_client)

agent = build_agent()

def test_agent_calculation():
    result = agent.handle_message("What is 150 * 4 + 50?")
    print(f"       → Response: '{result['response'][:100]}'")
    print(f"       → Tool used: {result['tool_used']}")
    # The agent should use the calculate tool
    assert result["tool_used"] == "calculate" or "650" in result["response"], \
        f"Expected calculate tool or 650 in response, got tool={result['tool_used']}"
test("Agent E2E: 'What is 150*4+50?' → calculate tool", test_agent_calculation)

def test_agent_list_files():
    result = agent.handle_message("List the files in my workspace")
    print(f"       → Response: '{result['response'][:100]}'")
    print(f"       → Tool used: {result['tool_used']}")
    assert result["tool_used"] == "list_files", f"Expected list_files, got {result['tool_used']}"
test("Agent E2E: 'List files' → list_files tool", test_agent_list_files)

def test_agent_greeting():
    agent.clear_memory()
    result = agent.handle_message("Hello! How are you?")
    print(f"       → Response: '{result['response'][:100]}'")
    assert result["tool_used"] is None, f"Greeting should not use a tool, got {result['tool_used']}"
test("Agent E2E: 'Hello!' → no tool (direct response)", test_agent_greeting)

# ================================================================
print()
print("=" * 60)
print("PHASE 8: PROMPT TEMPLATES")
print("=" * 60)

from llm.prompt_loader import PromptLoader

def test_prompt_system():
    p = PromptLoader.load("system.md")
    assert "WorkspaceOS" in p
    assert "{tools}" in p
    assert "Never guess" in p
test("Prompt: system.md loads with placeholders", test_prompt_system)

def test_prompt_planner():
    p = PromptLoader.load("planner.md")
    assert "{user_message}" in p
    assert "{tools}" in p
test("Prompt: planner.md loads with placeholders", test_prompt_planner)

def test_prompt_summarizer():
    p = PromptLoader.load("summarizer.md")
    assert "{tool_name}" in p or "{result}" in p
test("Prompt: summarizer.md loads with placeholders", test_prompt_summarizer)

# ================================================================
print()
print("=" * 60)
print("PHASE 9: HISTORY PERSISTENCE")
print("=" * 60)

from ui.history import save_history, load_history, clear_history

def test_history_save_load():
    msgs = [
        {"role": "user", "content": "test message 1"},
        {"role": "assistant", "content": "test reply 1"},
    ]
    save_history(msgs)
    loaded = load_history()
    assert len(loaded) == 2
    assert loaded[0]["content"] == "test message 1"
test("History: save and load", test_history_save_load)

def test_history_clear():
    clear_history()
    loaded = load_history()
    assert len(loaded) == 0
test("History: clear", test_history_clear)

# ================================================================
print()
print("=" * 60)
print("RESULTS")
print("=" * 60)
total = passed + failed
print(f"  Total:  {total}")
print(f"  Passed: {passed} ✅")
print(f"  Failed: {failed} ❌")
print()
if errors:
    print("  FAILURES:")
    for name, err in errors:
        print(f"    ❌ {name}")
        print(f"       {err}")
print()
if failed == 0:
    print("  🎉 ALL TESTS PASSED — PROJECT IS FULLY OPERATIONAL! 🎉")
else:
    print(f"  ⚠️  {failed} test(s) need attention.")
print("=" * 60)
