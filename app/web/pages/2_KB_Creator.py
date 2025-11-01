"""Knowledge Base Creator Page.

Converts business text into KB snippets.
"""

import asyncio
import sys
from pathlib import Path

import streamlit as st

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from app.lib.common.validators import validate_kb_input
from app.lib.kb_generator import KBGenerator
from app.lib.prompts.kb_system_prompt import KB_SYSTEM_PROMPT
from app.lib.services.gemini import GeminiClient
from app.web.shared.config import init_session_state


def load_default_prompt():
    """Load default system prompt from Python module."""
    return KB_SYSTEM_PROMPT


def main():
    """KB Creator page."""
    st.set_page_config(page_title='KB Creator', page_icon='📝', layout='wide')

    # Initialize session state with global settings
    init_session_state()

    st.title('📝 Knowledge Base Creator')
    st.markdown("""
    Automatic conversion of business texts into knowledge base snippets.
    """)

    # Initialize session state for page-specific data
    if 'kb_snippets' not in st.session_state:
        st.session_state.kb_snippets = None
    if 'kb_file_path' not in st.session_state:
        st.session_state.kb_file_path = None

    # Sidebar for settings
    with st.sidebar:
        st.markdown('---')
        st.subheader('⚙️ KB Creator Settings')

        # Temperature slider
        temperature = st.slider(
            'Temperature',
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            help='Lower value = more deterministic results',
        )

        # Auto-save option
        auto_save = st.checkbox(
            'Auto-save results',
            value=True,
            help='Automatically save snippets to file',
        )

        st.markdown('---')

        # Display model info
        st.markdown('### 🤖 AI Model')
        st.info("""
        **Generation Model:**
        Gemini 2.5 Flash
        _(thinking_budget: 0)_
        """)

        st.markdown('---')
        st.info("""
        **Tips:**
        - Paste complete business text
        - More context = better snippets
        - You can edit the system prompt below
        """)

    # Main content area
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader('📄 Input: Business Text')

        # Business text input
        business_text = st.text_area(
            'Paste text to process here:',
            height=300,
            placeholder="""Example:
Our company offers cloud computing services. Customers can choose between three plans:
- Basic ($10/month, 10GB storage)
- Pro ($30/month, 100GB storage, priority support)
- Enterprise (custom pricing, unlimited storage, dedicated account manager)

To change your plan, log in to the panel and click "Change Plan"...
            """,
            help='Text can include documentation, procedures, FAQs, etc.',
        )

        # Character/word count
        if business_text:
            char_count = len(business_text)
            word_count = len(business_text.split())
            st.caption(f'📊 {char_count:,} characters, ~{word_count:,} words')

            # Validation
            errors, warnings = validate_kb_input(business_text)

            # Display errors
            if errors:
                for err in errors:
                    st.error(f'❌ {err}')

            # Display warnings
            if warnings:
                for warn in warnings:
                    st.warning(f'⚠️ {warn}')

        # System prompt customization
        with st.expander('🎨 Edit System Prompt (Advanced)'):
            # Load from session state (Prompt Manager)
            default_prompt = st.session_state.get('kb_system_prompt', load_default_prompt())
            system_prompt = st.text_area(
                'System Prompt:',
                value=default_prompt,
                height=200,
                help='You can customize model instructions or edit in Prompt Manager',
            )

        # Generate button
        generate_btn = st.button(
            '🚀 Generate Knowledge Base Snippets',
            type='primary',
            use_container_width=True,
            disabled=not business_text.strip(),
        )

    with col2:
        st.subheader('✨ Output: KB Snippets')

        if generate_btn and business_text.strip():
            try:
                # Create generator
                with st.spinner('Connecting to Gemini API...'):
                    client = GeminiClient()
                    generator = KBGenerator(client=client)

                # Generate snippets
                with st.spinner('Generating snippets... This may take a moment.'):
                    snippets = asyncio.run(
                        generator.generate_snippets(
                            business_text=business_text,
                            system_prompt=system_prompt if system_prompt else None,
                            temperature=temperature,
                        )
                    )

                    st.session_state.kb_snippets = snippets

                    # Auto-save if enabled
                    if auto_save:
                        file_path = generator.save_snippets(snippets)
                        st.session_state.kb_file_path = file_path

                st.success('✅ Snippets generated successfully!')

            except Exception as e:
                st.error(f'❌ Error during generation: {str(e)}')

        # Display results
        if st.session_state.kb_snippets:
            # Show snippets
            st.markdown('**Generated snippets:**')
            st.text_area(
                'Results (you can copy):', value=st.session_state.kb_snippets, height=400, key='snippets_display'
            )

            # Download button
            st.download_button(
                label='💾 Download as .txt file',
                data=st.session_state.kb_snippets,
                file_name='kb_snippets.txt',
                mime='text/plain',
                use_container_width=True,
            )

            # Show saved file info
            if st.session_state.kb_file_path:
                st.info(f'📁 Saved to: `{st.session_state.kb_file_path}`')

            # Clear button
            if st.button('🗑️ Clear results', use_container_width=True):
                st.session_state.kb_snippets = None
                st.session_state.kb_file_path = None
                st.rerun()

        else:
            st.info("👈 Paste business text on the left and click 'Generate' to start")


if __name__ == '__main__':
    main()
