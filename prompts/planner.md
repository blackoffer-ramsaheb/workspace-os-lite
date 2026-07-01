Analyze the user's request and decide if a tool is needed.

If a tool is needed, respond with ONLY a JSON block:
```json
{"tool_name": "<name>", "parameters": {"<key>": "<value>"}}
```

If no tool is needed, respond directly to the user.

User request: {user_message}

Available tools:
{tools}
