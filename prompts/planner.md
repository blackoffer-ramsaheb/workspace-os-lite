Analyze the user's request and decide if a tool is needed to fulfill it.

RULES for Tool Selection:
1. ONLY select a tool if the user's request explicitly asks to perform an action (e.g. calculation, file read/write, listing, database lookup, report generation).
2. For simple greetings, small talk, questions about your identity, or conversational responses (like "Hello", "Hi", "How are you?"), do NOT use any tools. Respond directly in natural language.
3. If a tool is needed, respond with ONLY a JSON block:
```json
{"tool_name": "<name>", "parameters": {"<key>": "<value>"}}
```
4. If no tool is needed, respond directly to the user.

User request: {user_message}

Available tools:
{tools}
