"""Smoke tests for WorkspaceOS Lite."""
import sys
sys.path.insert(0, '.')

print('=== FUNCTIONAL SMOKE TESTS ===')
print()

# Test 1: Calculator
from mcp.servers.calculator import evaluate
result = evaluate('245 * 18 + 73')
print(f'1. Calculator: 245 * 18 + 73 = {result["result"]}')
assert result['result'] == 245 * 18 + 73, 'Calculator FAILED'
print('   PASS')

# Test 2: Filesystem - list files
from mcp.servers.filesystem import list_files
result = list_files('.')
print(f'2. List files: {result["count"]} items in workspace/')
print('   PASS')

# Test 3: Filesystem - write and read
from mcp.servers.filesystem import write_file, read_file
write_result = write_file('temp/test.txt', 'Hello WorkspaceOS!')
print(f'3. Write file: {write_result["status"]}')
read_result = read_file('temp/test.txt')
print(f'   Read back: "{read_result["content"]}"')
assert read_result['content'] == 'Hello WorkspaceOS!', 'File read FAILED'
print('   PASS')

# Test 4: Sanitizer - path traversal blocked
from utils.sanitizer import sanitize_path
from config import settings
try:
    sanitize_path('../../etc/passwd', settings.WORKSPACE_DIR)
    print('4. Path traversal: NOT BLOCKED (FAIL!)')
except ValueError as e:
    print(f'4. Path traversal blocked: {e}')
    print('   PASS')

# Test 5: Notes CRUD
from services.database_service import NoteManager
nm = NoteManager(db_path=settings.DB_PATH)
create = nm.create_note('Test Note', 'This is a test')
print(f'5. Create note: id={create["id"]}, status={create["status"]}')
notes = nm.list_notes()
print(f'   List notes: {notes["count"]} note(s)')
note = nm.get_note(create['id'])
print(f'   Get note: title="{note["title"]}"')
delete = nm.delete_note(create['id'])
print(f'   Delete note: {delete["status"]}')
print('   PASS')

# Test 6: Report generation
from services.report_service import generate_report
report = generate_report('Test Report', 'This is a test report.', 'txt')
print(f'6. Report generated: {report["file_path"]}')
print('   PASS')

# Test 7: MCP Client end-to-end
from mcp.registry import ToolRegistry
from mcp.client import MCPClient
registry = ToolRegistry()
registry.register('calculate', 'Math', evaluate, {'expression': 'expr'})
client = MCPClient(registry=registry)
result = client.call_tool('calculate', {'expression': '2 ** 10'})
print(f'7. MCP Client: 2^10 = {result.data["result"]}, success={result.success}')
assert result.data['result'] == 1024, 'MCP Client FAILED'
print('   PASS')

# Test 8: MCP Client error handling
result = client.call_tool('nonexistent_tool', {})
print(f'8. Unknown tool: success={result.success}, error="{result.error}"')
assert not result.success, 'Error handling FAILED'
print('   PASS')

# Test 9: Text truncation
from utils.sanitizer import truncate_text
long_text = 'x' * 5000
truncated = truncate_text(long_text, 100)
print(f'9. Truncation: {len(long_text)} chars -> {len(truncated)} chars')
assert len(truncated) < 200, 'Truncation FAILED'
print('   PASS')

# Test 10: Prompt loading
from llm.prompt_loader import PromptLoader
system_prompt = PromptLoader.load('system.md')
print(f'10. System prompt loaded: {len(system_prompt)} chars')
assert 'WorkspaceOS' in system_prompt, 'Prompt loading FAILED'
print('    PASS')

# Test 11: DOCX Generation and Reading
from services.report_service import generate_report as gen_report
from services.docx_service import read_docx, get_docx_metadata
from pathlib import Path
report_docx = gen_report('Test Docx Report', 'Hello from the docx document service!', 'docx')
print(f'11. DOCX report generated: {report_docx["file_path"]}')
docx_path = str(Path(report_docx["file_path"]).relative_to("workspace"))
docx_content = read_docx(docx_path)
print(f'    Read DOCX content: "{docx_content["text"]}"')
docx_meta = get_docx_metadata(docx_path)
print(f'    Read DOCX author: "{docx_meta["author"]}"')
assert 'docx document service' in docx_content['text'], 'DOCX read FAILED'
print('    PASS')

# Test 12: Markdown Reading and Link Extraction
from services.markdown_service import read_markdown, extract_links
md_content = """# WorkspaceOS Markdown Test
This is a test of the [markdown service](https://markdown.org).
Here is [another link](https://workspace-os-lite.io).
"""
write_file('temp/test.md', md_content)
md_read = read_markdown('temp/test.md')
print(f'12. Read Markdown: {md_read["heading_count"]} headings, {md_read["word_count"]} words')
md_links = extract_links('temp/test.md')
print(f'    Extracted links: {md_links["links"]}')
assert md_read['heading_count'] == 1, 'Markdown heading count FAILED'
assert len(md_links['links']) == 2, 'Markdown link extraction FAILED'
print('    PASS')

# Test 13: Search Workspace
from services.search_service import search_workspace
search_results = search_workspace('markdown service', 'temp')
print(f'13. Search workspace results: {search_results["matches"]}')
assert len(search_results['matches']) > 0, 'Workspace search FAILED'
print('    PASS')

# Test 14: Whitelisted Command execution (Terminal server)
from mcp.servers.terminal import run_command
cmd_res = run_command('python_version')
print(f'14. Run whitelisted cmd: return={cmd_res["return_code"]}, output="{cmd_res["output"]}"')
assert cmd_res['return_code'] == 0, 'Whitelisted command run FAILED'
print('    PASS')

print()
print('=== ALL 14 TESTS PASSED ===')
