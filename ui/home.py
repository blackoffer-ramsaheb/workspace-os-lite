"""Home page component for the Streamlit UI.

Renders the welcome screen with system info and quick-start guide.
"""

import streamlit as st
from config import settings


def render_home() -> None:
    """Render the home/welcome section of the UI."""

    st.markdown("### 👋 Welcome to WorkspaceOS Lite")
    st.markdown(
        "A fully local AI workspace powered by **Ollama** and the "
        "**Model Context Protocol (MCP)**. "
        "All processing happens on your machine — nothing leaves your laptop."
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 🛠️ What I Can Do")
        st.markdown(
            "- **Calculate** — math expressions\n"
            "- **Read files** — txt, md, json, py, csv\n"
            "- **Analyze CSV** — summary stats, queries\n"
            "- **Read PDFs** — extract text, search\n"
            "- **Manage notes** — create, search, delete\n"
            "- **Generate reports** — txt or docx\n"
            "- **Search workspace** — find text across files\n"
            "- **Run commands** — safe, whitelisted only"
        )

    with col2:
        st.markdown("#### 💡 Try Asking")
        st.markdown(
            '- *"What is 245 * 18 + 73?"*\n'
            '- *"List files in my workspace"*\n'
            '- *"Summarize the data in sales.csv"*\n'
            '- *"Read my report.pdf"*\n'
            '- *"Create a note titled Meeting Notes"*\n'
            '- *"Generate a report about Q3 goals"*\n'
            '- *"Search for \'budget\' in my files"*'
        )

    st.divider()

    st.caption(
        f"Model: **{settings.OLLAMA_MODEL}** · "
        f"Workspace: `{settings.WORKSPACE_DIR}` · "
        f"Version {settings.APP_VERSION}"
    )
