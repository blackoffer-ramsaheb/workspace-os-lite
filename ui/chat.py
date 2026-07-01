"""Chat interface component for Streamlit."""

import streamlit as st
from agent.agent import WorkspaceAgent
from utils.logger import get_logger

logger = get_logger(__name__)


def render_chat(agent: WorkspaceAgent) -> None:
    """Render the chat interface.

    Displays conversation history and handles user input.

    Args:
        agent: The WorkspaceAgent instance.
    """
    # Initialize message history in session state
    if "messages" not in st.session_state:
        from ui.history import load_history
        st.session_state.messages = load_history()

    # Show welcome screen if no messages
    if not st.session_state.messages:
        from ui.home import render_home
        render_home()

    # Display existing messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

            # Show tool badge if a tool was used
            if msg.get("tool_used"):
                st.caption(f"🛠️ Tool used: `{msg['tool_used']}`")

    # Chat input
    if prompt := st.chat_input("Ask me anything..."):
        # Show user message
        st.session_state.messages.append({
            "role": "user",
            "content": prompt,
        })
        from ui.history import save_history
        save_history(st.session_state.messages)
        
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get agent response
        with st.chat_message("assistant"):
            with st.spinner("🧠 Thinking..."):
                try:
                    result = agent.handle_message(prompt)
                    response = result["response"]
                    tool_used = result.get("tool_used")

                    st.markdown(response)

                    if tool_used:
                        st.caption(f"🛠️ Tool used: `{tool_used}`")

                    # Store in session state
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response,
                        "tool_used": tool_used,
                    })
                    save_history(st.session_state.messages)

                except Exception as e:
                    error_msg = f"An error occurred: {str(e)}"
                    logger.error("Chat error: %s", str(e))
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg,
                    })
                    save_history(st.session_state.messages)
