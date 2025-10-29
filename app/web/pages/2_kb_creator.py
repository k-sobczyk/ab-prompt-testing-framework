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
from app.web.shared.config import init_session_state, render_global_settings_sidebar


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
    Automatyczna konwersja tekstów biznesowych na snippety bazy wiedzy.
    """)

    # Initialize session state for page-specific data
    if 'kb_snippets' not in st.session_state:
        st.session_state.kb_snippets = None
    if 'kb_file_path' not in st.session_state:
        st.session_state.kb_file_path = None

    # Sidebar for settings
    with st.sidebar:
        # Render global settings
        render_global_settings_sidebar()

        st.markdown('---')
        st.subheader('⚙️ Ustawienia KB')

        # Temperature slider (use global default)
        temperature = st.slider(
            'Temperature',
            min_value=0.0,
            max_value=1.0,
            value=st.session_state.get('temperature', 0.7),
            step=0.1,
            help='Niższa wartość = bardziej deterministyczne wyniki',
        )

        # Auto-save option (use global default)
        auto_save = st.checkbox(
            'Auto-save wyników',
            value=st.session_state.get('auto_save', True),
            help='Automatycznie zapisuj snippety do pliku',
        )

        st.markdown('---')
        st.info("""
        **Wskazówki:**
        - Wklej kompletny tekst biznesowy
        - Im więcej kontekstu, tym lepsze snippety
        - Możesz edytować system prompt poniżej
        """)

    # Main content area
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader('📄 Input: Tekst biznesowy')

        # Business text input
        business_text = st.text_area(
            'Wklej tutaj tekst do przetworzenia:',
            height=300,
            placeholder="""Przykład:
Nasza firma oferuje usługi cloud computing. Klienci mogą wybrać między trzema planami:
- Basic ($10/miesiąc, 10GB storage)
- Pro ($30/miesiąc, 100GB storage, priority support)
- Enterprise (custom pricing, unlimited storage, dedicated account manager)

Aby zmienić plan, zaloguj się do panelu i kliknij "Change Plan"...
            """,
            help='Tekst może zawierać dokumentację, procedury, FAQ, itp.',
        )

        # Character/word count
        if business_text:
            char_count = len(business_text)
            word_count = len(business_text.split())
            st.caption(f'📊 {char_count:,} znaków, ~{word_count:,} słów')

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
        with st.expander('🎨 Edytuj System Prompt (Advanced)'):
            # Load from session state (Prompt Manager)
            default_prompt = st.session_state.get('kb_system_prompt', load_default_prompt())
            system_prompt = st.text_area(
                'System Prompt:',
                value=default_prompt,
                height=200,
                help='Możesz dostosować instrukcje dla modelu lub edytować w Prompt Manager',
            )

        # Generate button
        generate_btn = st.button(
            '🚀 Generate Knowledge Base Snippets',
            type='primary',
            use_container_width=True,
            disabled=not business_text.strip(),
        )

    with col2:
        st.subheader('✨ Output: Snippety KB')

        if generate_btn and business_text.strip():
            try:
                # Create generator
                with st.spinner('Łączenie z Gemini API...'):
                    client = GeminiClient()
                    generator = KBGenerator(client=client)

                # Generate snippets
                with st.spinner('Generowanie snippetów... To może potrwać chwilę.'):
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

                st.success('✅ Snippety wygenerowane pomyślnie!')

            except Exception as e:
                st.error(f'❌ Błąd podczas generowania: {str(e)}')

        # Display results
        if st.session_state.kb_snippets:
            # Show snippets
            st.markdown('**Wygenerowane snippety:**')
            st.text_area(
                'Wyniki (możesz skopiować):', value=st.session_state.kb_snippets, height=400, key='snippets_display'
            )

            # Download button
            st.download_button(
                label='💾 Pobierz jako plik .txt',
                data=st.session_state.kb_snippets,
                file_name='kb_snippets.txt',
                mime='text/plain',
                use_container_width=True,
            )

            # Show saved file info
            if st.session_state.kb_file_path:
                st.info(f'📁 Zapisano do: `{st.session_state.kb_file_path}`')

            # Clear button
            if st.button('🗑️ Wyczyść wyniki', use_container_width=True):
                st.session_state.kb_snippets = None
                st.session_state.kb_file_path = None
                st.rerun()

        else:
            st.info("👈 Wklej tekst biznesowy po lewej i kliknij 'Generate' aby rozpocząć")

    # Instructions
    st.markdown('---')
    with st.expander('📖 Jak używać KB Creator?'):
        st.markdown("""
        ### Krok po kroku:

        1. **Przygotuj tekst**:
           - Skopiuj dokumentację, procedury lub FAQ
           - Może to być surowy tekst, markdown, lub skopiowane ze strony

        2. **Wklej do pola Input**:
           - Im więcej kontekstu, tym lepsze wyniki
           - Nie musisz formatować tekstu

        3. **(Opcjonalnie) Dostosuj settings**:
           - Temperature: niższa = bardziej deterministyczne
           - System Prompt: zmień instrukcje dla modelu

        4. **Kliknij Generate**:
           - Poczekaj na wyniki (zazwyczaj 10-30 sekund)
           - Snippety pojawią się po prawej stronie

        5. **Użyj wyników**:
           - Skopiuj bezpośrednio z pola tekstowego
           - Pobierz jako plik .txt
           - Wyniki są auto-zapisane w folderze `data/`

        ### Przykładowe zastosowania:
        - Konwersja dokumentacji API na Q&A
        - Przetwarzanie procedur biznesowych
        - Tworzenie FAQ z długich tekstów
        - Ekstrakcja kluczowych informacji z raportów
        """)


if __name__ == '__main__':
    main()
