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
from app.web.shared.config import init_session_state, render_global_settings_sidebar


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
    """Render sidebar with global and test-specific settings."""
    with st.sidebar:
        # Render global settings
        render_global_settings_sidebar()

        st.markdown('---')
        st.subheader('⚙️ Ustawienia Testów')

        # Number of tests (use global default)
        num_tests = st.slider(
            'Liczba testów (N)',
            min_value=1,
            max_value=50,
            value=st.session_state.get('num_tests', 10),
            help='Ile razy uruchomić każdy prompt',
        )

        # Temperature (use global default)
        temperature = st.slider(
            'Temperature',
            min_value=0.0,
            max_value=1.0,
            value=st.session_state.get('temperature', 0.7),
            step=0.1,
            help='Wyższa wartość = bardziej kreatywne odpowiedzi',
        )

        st.markdown('---')
        st.info(f"""
        **Parametry:**
        - Testy: {num_tests} × 2 = {num_tests * 2} wywołań API
        - Czas: ~{num_tests * 2 * 3}-{num_tests * 2 * 5} sekund
        - Analiza: dodatkowe ~10-20 sekund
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
    Porównaj dwie wersje promptów i otrzymaj szczegółową analizę z modelu reasoning.
    """)

    # Render sidebar and get settings
    num_tests, temperature = render_sidebar_settings()

    # Main content
    st.subheader('📝 Konfiguracja Testów')

    # Load from template if available
    template_prompt_a = st.session_state.get('ab_template_prompt_a', '')
    template_prompt_b = st.session_state.get('ab_template_prompt_b', '')
    template_test_case = st.session_state.get('ab_template_test_case', '')

    # Clear template flags after loading
    if template_prompt_a:
        st.info('✅ Template loaded from Prompt Manager! Review and customize below.')
        del st.session_state.ab_template_prompt_a
        del st.session_state.ab_template_prompt_b
        del st.session_state.ab_template_test_case

    # Prompt A
    st.markdown('### 🅰️ Prompt A (Pierwsza wersja)')
    prompt_a = st.text_area(
        'Wpisz Prompt A:',
        value=template_prompt_a,
        height=150,
        placeholder="""Przykład:
You are a professional customer support assistant. Provide accurate, concise information about our return policy. Be professional and formal in your communication.""",
        key='prompt_a',
        help='Pierwsza wersja promptu do porównania',
    )

    # Prompt B
    st.markdown('### 🅱️ Prompt B (Druga wersja)')
    prompt_b = st.text_area(
        'Wpisz Prompt B:',
        value=template_prompt_b,
        height=150,
        placeholder="""Przykład:
You're a friendly customer support agent! Help customers with returns in a warm, conversational tone. Make them feel heard and valued while providing helpful information.""",
        key='prompt_b',
        help='Druga wersja promptu do porównania',
    )

    # Test case
    st.markdown('### 🎯 Test Case')
    test_case = st.text_area(
        'Scenariusz testowy / pytanie:',
        value=template_test_case,
        height=100,
        placeholder="""Przykład:
Customer: "I received a damaged laptop. What should I do to get a refund?"
Context: E-commerce store, electronics, 30-day return policy.""",
        key='test_case',
        help='Pytanie lub scenariusz, który będzie używany w testach',
    )

    # Validation and cost estimation
    display_validation_and_cost(prompt_a, prompt_b, test_case, num_tests)

    # Advanced settings
    with st.expander('🎨 Advanced: Custom Analysis Prompt'):
        # Load from session state (Prompt Manager)
        default_analysis = st.session_state.get('ab_analysis_prompt', load_default_analysis_prompt())
        custom_analysis = st.text_area(
            'Dostosuj instrukcje analizy:',
            value=default_analysis,
            height=200,
            help='Możesz zmienić sposób analizy wyników przez Gemini Pro lub edytować w Prompt Manager',
        )

    # Run tests button
    st.markdown('---')
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        run_btn = st.button(
            '🚀 Uruchom Testy A/B',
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
            with st.spinner('Inicjalizacja...'):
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
            status_text.text('Uruchamianie testów A/B...')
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
            status_text.text('Generowanie raportu analizy (Gemini Pro)...')
            progress_bar.progress(0.95)

            report, report_path = report_gen.generate_and_save(
                result=result, custom_instructions=custom_analysis if custom_analysis else None
            )

            st.session_state.ab_report = report
            st.session_state.ab_report_path = report_path

            progress_bar.progress(1.0)
            status_text.empty()
            progress_bar.empty()

            st.success(f'✅ Testy zakończone! Wykonano {num_tests * 2} wywołań API.')

        except Exception as e:
            st.error(f'❌ Błąd podczas testów: {str(e)}')
            st.exception(e)

    # Display results
    if st.session_state.ab_result:
        st.markdown('---')
        st.subheader('📊 Wyniki Testów')

        # Quick stats
        summary = ReportGenerator().generate_summary(st.session_state.ab_result)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric('Liczba testów', summary['total_tests'])
        with col2:
            st.metric('Prompt A - Śr. długość', f'{summary["prompt_a"]["avg_length"]:.0f} znaków')
        with col3:
            st.metric(
                'Prompt B - Śr. długość',
                f'{summary["prompt_b"]["avg_length"]:.0f} znaków',
                delta=f'{summary["length_difference_pct"]:.1f}%',
            )

        # Results table
        with st.expander('📋 Szczegóły wszystkich testów (tabela)'):
            df = st.session_state.ab_result.to_dataframe()
            st.dataframe(df, use_container_width=True, height=400)

        # CSV download
        st.download_button(
            label='💾 Pobierz wyniki (CSV)',
            data=st.session_state.ab_result.to_dataframe().to_csv(index=False),
            file_name='ab_test_results.csv',
            mime='text/csv',
        )

        st.info(f'📁 Wyniki zapisane: `{st.session_state.ab_csv_path}`')

    # Display report
    if st.session_state.ab_report:
        st.markdown('---')
        st.subheader('🧠 Analiza Reasoning (Gemini 2.5 Pro)')

        # Show report
        st.markdown(st.session_state.ab_report)

        # Download report
        st.download_button(
            label='💾 Pobierz raport (Markdown)',
            data=st.session_state.ab_report,
            file_name='ab_analysis_report.md',
            mime='text/markdown',
        )

        st.success(f'📁 Raport zapisany: `{st.session_state.ab_report_path}`')

        # Clear button
        if st.button('🗑️ Wyczyść wyniki i rozpocznij nowe testy'):
            st.session_state.ab_result = None
            st.session_state.ab_report = None
            st.session_state.ab_csv_path = None
            st.session_state.ab_report_path = None
            st.rerun()

    # Instructions
    st.markdown('---')
    with st.expander('📖 Jak używać A/B Testing?'):
        st.markdown("""
        ### Krok po kroku:

        1. **Przygotuj dwa prompty**:
           - Prompt A: pierwsza wersja
           - Prompt B: druga wersja (zmodyfikowana)
           - Mogą różnić się tonem, stylem, instrukcjami

        2. **Zdefiniuj test case**:
           - Przykładowe pytanie użytkownika
           - Scenariusz do przetestowania
           - Może zawierać kontekst biznesowy

        3. **Ustaw parametry**:
           - Liczba testów (1-50)
           - Temperature (0.0-1.0)
           - Opcjonalnie: custom analysis prompt

        4. **Uruchom testy**:
           - Kliknij "Uruchom Testy A/B"
           - Poczekaj na wyniki (może to potrwać kilka minut)
           - Progress bar pokaże postęp

        5. **Analizuj wyniki**:
           - Zobacz quick stats (metryki podstawowe)
           - Przejrzyj szczegółową tabelę odpowiedzi
           - Przeczytaj raport reasoning od Gemini Pro

        6. **Podejmij decyzję**:
           - Model dostarczy rekomendację
           - Możesz porównać odpowiedzi ręcznie w tabeli
           - Zapisz raport do późniejszej analizy

        ### Przykładowe scenariusze:
        - Formal vs. Conversational tone
        - Krótkie vs. szczegółowe instrukcje
        - Różne role (assistant vs. expert)
        - Z/bez przykładów w prompcie
        """)


if __name__ == '__main__':
    main()
