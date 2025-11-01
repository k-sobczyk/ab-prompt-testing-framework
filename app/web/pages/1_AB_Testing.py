"""A/B Testing Page.

Compare two prompt versions with reasoning analysis.
"""

import asyncio
import sys
from pathlib import Path

import streamlit as st

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from app.lib.ab_tester import ABTester
from app.lib.common.validators import estimate_ab_cost, validate_ab_prompts
from app.lib.prompts.ab_analysis_prompt import AB_ANALYSIS_PROMPT
from app.lib.report_generator import ReportGenerator
from app.lib.services.gemini import GeminiClient
from app.web.shared.config import init_session_state


def load_default_analysis_prompt():
    """Load default analysis prompt from Python module."""
    return AB_ANALYSIS_PROMPT


def init_page_session_state():
    """Initialize page-specific session state."""
    if 'ab_result' not in st.session_state:
        st.session_state.ab_result = None
    if 'ab_report' not in st.session_state:
        st.session_state.ab_report = None
    if 'ab_csv_path' not in st.session_state:
        st.session_state.ab_csv_path = None
    if 'ab_report_path' not in st.session_state:
        st.session_state.ab_report_path = None


def render_sidebar_settings():
    """Render sidebar with A/B testing specific settings."""
    with st.sidebar:
        st.markdown('---')
        st.subheader('⚙️ A/B Testing Settings')

        # Number of tests
        num_tests = st.slider(
            'Number of Tests (N)',
            min_value=1,
            max_value=50,
            value=10,
            help='How many times to run each prompt',
        )

        # Temperature
        temperature = st.slider(
            'Temperature',
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            help='Higher value = more creative responses',
        )

        st.markdown('---')

        # Display model info
        st.markdown('### 🤖 AI Models')
        st.info("""
        **Generation Model:**
        Gemini 2.5 Flash
        _(thinking_budget: 0)_

        **Analysis Model:**
        Gemini 2.5 Pro
        """)

        st.markdown('---')
        st.info(f"""
        **Parameters:**
        - Tests: {num_tests} × 2 = {num_tests * 2} API calls
        - Time: ~{num_tests * 2 * 3}-{num_tests * 2 * 5} seconds
        - Analysis: additional ~10-20 seconds
        """)

    return num_tests, temperature


def display_validation_and_cost(prompt_a, prompt_b, test_case, num_tests):
    """Display validation errors/warnings and cost estimation."""
    if not (prompt_a or prompt_b or test_case):
        return

    errors, warnings = validate_ab_prompts(prompt_a, prompt_b, test_case, num_tests)

    # Display errors
    for err in errors:
        st.error(f'❌ {err}')

    # Display warnings
    for warn in warnings:
        st.warning(f'⚠️ {warn}')

    # Cost estimation
    if prompt_a and prompt_b and test_case and not errors:
        cost_info = estimate_ab_cost(num_tests, prompt_a, prompt_b, test_case)

        with st.expander('💰 Cost Estimate'):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric('Total Cost', f'${cost_info["total"]:.4f}')
            with col2:
                st.metric('Input Tokens', f'{cost_info["input_tokens"]:,}')
            with col3:
                st.metric('Output Tokens', f'{cost_info["output_tokens"]:,}')

            st.caption('**Breakdown:**')
            st.caption(f'- Generation: ${cost_info["breakdown"]["generation"]:.4f}')
            st.caption(f'- Analysis (Pro): ${cost_info["breakdown"]["analysis"]:.4f}')


def main():
    """A/B Testing page."""
    st.set_page_config(page_title='A/B Testing', page_icon='🔬', layout='wide')

    # Initialize session state
    init_session_state()
    init_page_session_state()

    st.title('🔬 A/B Prompt Testing')
    st.markdown("""
    Compare two prompt versions and receive detailed analysis from the reasoning model.
    """)

    # Render sidebar and get settings
    num_tests, temperature = render_sidebar_settings()

    # Main content
    st.subheader('📝 Test Configuration')

    # Prompt A
    st.markdown('### 🅰️ Prompt A (First version)')
    prompt_a = st.text_area(
        'Enter Prompt A:',
        value='',
        height=150,
        placeholder="""Example:
You are a professional customer support assistant. Provide accurate, concise information about our return policy. Be professional and formal in your communication.""",
        key='prompt_a',
        help='First prompt version to compare',
    )

    # Prompt B
    st.markdown('### 🅱️ Prompt B (Second version)')
    prompt_b = st.text_area(
        'Enter Prompt B:',
        value='',
        height=150,
        placeholder="""Example:
You're a friendly customer support agent! Help customers with returns in a warm, conversational tone. Make them feel heard and valued while providing helpful information.""",
        key='prompt_b',
        help='Second prompt version to compare',
    )

    # Test case
    st.markdown('### 🎯 Test Case')
    test_case = st.text_area(
        'Test scenario / question:',
        value='',
        height=100,
        placeholder="""Example:
Customer: "I received a damaged laptop. What should I do to get a refund?"
Context: E-commerce store, electronics, 30-day return policy.""",
        key='test_case',
        help='Question or scenario that will be used in tests',
    )

    # Validation and cost estimation
    display_validation_and_cost(prompt_a, prompt_b, test_case, num_tests)

    # Advanced settings
    with st.expander('🎨 Advanced: Custom Analysis Prompt'):
        # Load from session state (Prompt Manager)
        default_analysis = st.session_state.get('ab_analysis_prompt', load_default_analysis_prompt())
        custom_analysis = st.text_area(
            'Customize analysis instructions:',
            value=default_analysis,
            height=200,
            help='You can change how Gemini Pro analyzes results or edit in Prompt Manager',
        )

    # Run tests button
    st.markdown('---')
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        run_btn = st.button(
            '🚀 Run A/B Tests',
            type='primary',
            use_container_width=True,
            disabled=not (
                prompt_a and prompt_a.strip() and prompt_b and prompt_b.strip() and test_case and test_case.strip()
            ),
        )

    # Run tests
    if run_btn:
        try:
            # Initialize clients
            with st.spinner('Initializing...'):
                client = GeminiClient()
                tester = ABTester(client=client)
                report_gen = ReportGenerator(client=client)

            # Progress bar
            progress_bar = st.progress(0)
            status_text = st.empty()

            def progress_callback(current, total):
                progress = current / total
                progress_bar.progress(progress)
                status_text.text(f'Test {current}/{total}...')

            # Run A/B tests
            status_text.text('Running A/B tests...')
            result, csv_path = asyncio.run(
                tester.run_and_save(
                    prompt_a=prompt_a or '',
                    prompt_b=prompt_b or '',
                    test_case=test_case or '',
                    num_tests=num_tests,
                    temperature=temperature,
                    progress_callback=progress_callback,
                )
            )

            st.session_state.ab_result = result
            st.session_state.ab_csv_path = csv_path

            # Generate analysis report
            status_text.text('Generating analysis report (Gemini Pro)...')
            progress_bar.progress(0.95)

            report, report_path = report_gen.generate_and_save(
                result=result, custom_instructions=custom_analysis if custom_analysis else None
            )

            st.session_state.ab_report = report
            st.session_state.ab_report_path = report_path

            progress_bar.progress(1.0)
            status_text.empty()
            progress_bar.empty()

            st.success(f'✅ Tests completed! Made {num_tests * 2} API calls.')

        except Exception as e:
            st.error(f'❌ Error during tests: {str(e)}')
            st.exception(e)

    # Display results
    if st.session_state.ab_result:
        st.markdown('---')
        st.subheader('📊 Test Results')

        # Quick stats
        summary = ReportGenerator().generate_summary(st.session_state.ab_result)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric('Number of tests', summary['total_tests'])
        with col2:
            st.metric('Prompt A - Avg. length', f'{summary["prompt_a"]["avg_length"]:.0f} characters')
        with col3:
            st.metric(
                'Prompt B - Avg. length',
                f'{summary["prompt_b"]["avg_length"]:.0f} characters',
                delta=f'{summary["length_difference_pct"]:.1f}%',
            )

        # Results table
        with st.expander('📋 All test details (table)'):
            df = st.session_state.ab_result.to_dataframe()
            st.dataframe(df, use_container_width=True, height=400)

        # CSV download
        st.download_button(
            label='💾 Download results (CSV)',
            data=st.session_state.ab_result.to_dataframe().to_csv(index=False),
            file_name='ab_test_results.csv',
            mime='text/csv',
        )

        st.info(f'📁 Results saved: `{st.session_state.ab_csv_path}`')

    # Display report
    if st.session_state.ab_report:
        st.markdown('---')
        st.subheader('🧠 Reasoning Analysis (Gemini 2.5 Pro)')

        # Show report
        st.markdown(st.session_state.ab_report)

        # Download report
        st.download_button(
            label='💾 Download report (Markdown)',
            data=st.session_state.ab_report,
            file_name='ab_analysis_report.md',
            mime='text/markdown',
        )

        st.success(f'📁 Report saved: `{st.session_state.ab_report_path}`')

        # Clear button
        if st.button('🗑️ Clear results and start new tests'):
            st.session_state.ab_result = None
            st.session_state.ab_report = None
            st.session_state.ab_csv_path = None
            st.session_state.ab_report_path = None
            st.rerun()


if __name__ == '__main__':
    main()
