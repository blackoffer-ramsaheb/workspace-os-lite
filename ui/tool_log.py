"""Tool execution log component.

Displays a log of recent tool invocations in an expander.
"""

import streamlit as st


def render_tool_log() -> None:
    """Render the tool execution log.

    Shows recent tool calls from the conversation in a collapsible section.
    """
    messages = st.session_state.get("messages", [])

    tool_messages = [
        msg for msg in messages
        if msg.get("tool_used")
    ]

    if not tool_messages:
        return

    with st.expander(f"📝 Tool Log ({len(tool_messages)} calls)", expanded=False):
        for i, msg in enumerate(reversed(tool_messages), 1):
            st.markdown(
                f"**{i}.** `{msg['tool_used']}` — "
                f"{msg['content'][:100]}..."
                if len(msg['content']) > 100
                else f"**{i}.** `{msg['tool_used']}` — {msg['content']}"
            )
