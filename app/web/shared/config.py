"""Shared Streamlit configuration and components."""

import sys
from pathlib import Path

import streamlit as st

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from app.lib.prompts.ab_analysis_prompt import AB_ANALYSIS_PROMPT
from app.lib.prompts.kb_system_prompt import KB_SYSTEM_PROMPT


def init_session_state() -> None:
    """Initialize all session state variables for the application."""
    # Initialize prompts if not already set
    if 'kb_system_prompt' not in st.session_state:
        st.session_state.kb_system_prompt = KB_SYSTEM_PROMPT

    if 'ab_analysis_prompt' not in st.session_state:
        st.session_state.ab_analysis_prompt = AB_ANALYSIS_PROMPT


def render_navigation_hint(current_page: str) -> None:
    """Render navigation hint at bottom of sidebar.

    Args:
        current_page: Name of current page ('home', 'prompt_panel', 'ab_testing', 'kb_creator')
    """
    st.sidebar.markdown('---')
    st.sidebar.markdown('### 🧭 Navigation')

    pages = {
        'home': ('🏠 Start Menu', 'streamlit_app.py'),
        'prompt_panel': ('📝 Prompt Panel', 'pages/0_Prompt_Panel.py'),
        'ab_testing': ('🔬 A/B Testing', 'pages/1_AB_Testing.py'),
        'kb_creator': ('📚 KB Creator', 'pages/2_KB_Creator.py'),
    }

    for page_id, (label, _) in pages.items():
        if page_id != current_page:
            if st.sidebar.button(label, use_container_width=True):
                st.switch_page(pages[page_id][1])
