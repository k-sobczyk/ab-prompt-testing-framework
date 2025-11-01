"""AB Prompt Testing Framework - Main Streamlit App.

Simple interface for non-technical users.
"""

import sys
from pathlib import Path

import streamlit as st

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.lib.services.gemini import GeminiClient


def check_api_key():
    """Check if API key is configured and valid."""
    try:
        _ = GeminiClient()
        return True, 'API key loaded successfully'
    except Exception as e:
        return False, str(e)


def main():
    """Main landing page."""
    st.set_page_config(page_title='Start Menu', page_icon='🏠', layout='wide', initial_sidebar_state='expanded')

    # Header
    st.title('🧪 AB Prompt Testing Framework')
    st.markdown("""
    Framework for A/B prompt testing and automatic creation of knowledge base materials for LLM models.

    **Select a mode from the left sidebar:**
    - **Prompt Manager**: Manage prompts and templates
    - **A/B Testing**: Compare two prompt versions with reasoning analysis
    - **KB Creator**: Generate knowledge base snippets from business texts
    """)

    # API Key status
    st.sidebar.title('⚙️ Configuration')

    with st.sidebar:
        api_valid, api_message = check_api_key()

        if api_valid:
            st.success('✅ API Key configured')
        else:
            st.error('❌ API Key problem')
            st.error(api_message)
            st.markdown("""
            **How to configure:**
            1. Copy `.env.example` to `.env`
            2. Add your `GEMINI_API_KEY`
            3. Restart the application

            Get your API key at: [Google AI Studio](https://aistudio.google.com/apikey)
            """)

    # Instructions
    st.markdown('---')

    col1, col2 = st.columns(2)

    with col1:
        st.subheader('📝 Knowledge Base Creator')
        with st.expander('📖 How to use KB Creator?'):
            st.markdown("""
            ### Step by step:

            1. **Prepare text**:
               - Copy documentation, procedures, or FAQ
               - Can be raw text, markdown, or copied from a webpage

            2. **Paste into Input field**:
               - More context = better results
               - No need to format the text

            3. **(Optional) Adjust settings**:
               - Temperature: lower = more deterministic
               - System Prompt: change model instructions

            4. **Click Generate**:
               - Wait for results (usually 10-30 seconds)
               - Snippets will appear on the right side

            5. **Use the results**:
               - Copy directly from the text field
               - Download as .txt file
               - Results are auto-saved in the `data/` folder

            ### Example applications:
            - Convert API documentation to Q&A
            - Process business procedures
            - Create FAQ from long texts
            - Extract key information from reports
            """)

    with col2:
        st.subheader('🔬 A/B Testing')
        with st.expander('📖 How to use A/B Testing?'):
            st.markdown("""
            ### Step by step:

            1. **Prepare two prompts**:
               - Prompt A: first version
               - Prompt B: second version (modified)
               - Can differ in tone, style, instructions

            2. **Define test case**:
               - Sample user question
               - Scenario to test
               - Can include business context

            3. **Set parameters**:
               - Number of tests (1-50)
               - Temperature (0.0-1.0)
               - Optional: custom analysis prompt

            4. **Run tests**:
               - Click "Run A/B Tests"
               - Wait for results (may take a few minutes)
               - Progress bar will show progress

            5. **Analyze results**:
               - View quick stats (basic metrics)
               - Review detailed response table
               - Read the reasoning report from Gemini Pro

            6. **Make a decision**:
               - Model will provide a recommendation
               - You can manually compare responses in the table
               - Save the report for later analysis

            ### Example scenarios:
            - Formal vs. Conversational tone
            - Short vs. detailed instructions
            - Different roles (assistant vs. expert)
            - With/without examples in prompt
            """)

    # Footer
    st.markdown('---')
    st.markdown(
        """
    <div style='text-align: center; color: #666;'>
        <p>Powered by Google Gemini 2.5 Flash & 2.5 Pro</p>
        <p>For complete documentation, check <code>README.md</code></p>
    </div>
    """,
        unsafe_allow_html=True,
    )


if __name__ == '__main__':
    main()
