"""Shared Streamlit configuration and components."""

import sys
from pathlib import Path

import streamlit as st

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from app.lib.common.ui_config import init_ui_settings
from app.lib.prompts.ab_analysis_prompt import AB_ANALYSIS_PROMPT
from app.lib.prompts.kb_system_prompt import KB_SYSTEM_PROMPT


def init_session_state() -> None:
    """Initialize all session state variables for the application."""
    # Initialize UI settings (num_tests, temperature, etc.)
    init_ui_settings(st.session_state)  # type: ignore[arg-type]

    # Initialize prompts if not already set
    if 'kb_system_prompt' not in st.session_state:
        st.session_state.kb_system_prompt = KB_SYSTEM_PROMPT

    if 'ab_analysis_prompt' not in st.session_state:
        st.session_state.ab_analysis_prompt = AB_ANALYSIS_PROMPT


def render_global_settings_sidebar() -> None:
    """Render global settings in sidebar (call on every page)."""
    st.sidebar.markdown('---')
    st.sidebar.title('⚙️ Global Settings')

    # Number of tests slider
    st.session_state.num_tests = st.sidebar.slider(
        'Default Tests',
        min_value=1,
        max_value=50,
        value=st.session_state.get('num_tests', 10),
        help='Default number of tests for A/B testing',
    )

    # Temperature slider
    st.session_state.temperature = st.sidebar.slider(
        'Default Temperature',
        min_value=0.0,
        max_value=1.0,
        value=st.session_state.get('temperature', 0.7),
        step=0.1,
        help='Default temperature for AI generation (higher = more creative)',
    )

    # Auto-save checkbox
    st.session_state.auto_save = st.sidebar.checkbox(
        'Auto-save Results',
        value=st.session_state.get('auto_save', True),
        help='Automatically save results to files',
    )

    # Model preference
    st.session_state.model_preference = st.sidebar.selectbox(
        'Preferred Model',
        options=['flash', 'pro'],
        index=['flash', 'pro'].index(st.session_state.get('model_preference', 'flash')),
        help='Flash: Faster, cheaper | Pro: More powerful, expensive',
        format_func=lambda x: 'Gemini 2.0 Flash (Fast)' if x == 'flash' else 'Gemini 2.5 Pro (Powerful)',
    )


def render_navigation_hint(current_page: str) -> None:
    """Render navigation hint at bottom of sidebar.

    Args:
        current_page: Name of current page ('home', 'prompt_manager', 'ab_testing', 'kb_creator')
    """
    st.sidebar.markdown('---')
    st.sidebar.markdown('### 🧭 Navigation')

    pages = {
        'home': ('🏠 Home', 'streamlit_app.py'),
        'prompt_manager': ('📝 Prompt Manager', 'pages/0_prompt_manager.py'),
        'ab_testing': ('🔬 A/B Testing', 'pages/1_ab_testing.py'),
        'kb_creator': ('📚 KB Creator', 'pages/2_kb_creator.py'),
    }

    for page_id, (label, _) in pages.items():
        if page_id != current_page:
            if st.sidebar.button(label, use_container_width=True):
                st.switch_page(pages[page_id][1])
