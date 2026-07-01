"""Sidebar component for the Streamlit UI."""

import streamlit as st
from config import settings


def render_sidebar(ollama_healthy: bool, tools: list[str]) -> None:
    """Render the sidebar with system status and tool info.

    Args:
        ollama_healthy: Whether Ollama is reachable.
        tools: List of registered tool names.
    """
    with st.sidebar:
        st.markdown("## ⚙️ System Status")

        # Ollama status
        if ollama_healthy:
            st.success(f"✅ Ollama ({settings.OLLAMA_MODEL})")
        else:
            st.error("❌ Ollama is not running")
            st.caption("Start with: `ollama serve`")

        st.divider()

        # Available tools
        st.markdown("## 🛠️ Available Tools")
        if tools:
            for tool_name in tools:
                st.markdown(f"- `{tool_name}`")
            st.caption(f"{len(tools)} tools registered")
        else:
            st.warning("No tools registered")

        st.divider()

        # Actions
        st.markdown("## 💬 Actions")
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            from ui.history import clear_history
            clear_history()
            if "agent" in st.session_state:
                del st.session_state["agent"]
            if "ollama_healthy" in st.session_state:
                del st.session_state["ollama_healthy"]
            st.rerun()

        st.divider()

        # Info
        st.caption(f"v{settings.APP_VERSION}")
        st.caption(f"Model: {settings.OLLAMA_MODEL}")
        st.caption(f"Workspace: {settings.WORKSPACE_DIR}")
