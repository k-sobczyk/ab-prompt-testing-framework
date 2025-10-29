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
    st.set_page_config(
        page_title='AB Prompt Testing Framework', page_icon='🧪', layout='wide', initial_sidebar_state='expanded'
    )

    # Header
    st.title('🧪 AB Prompt Testing Framework')
    st.markdown("""
    Framework do testowania A/B promptów oraz automatycznej kreacji materiałów do bazy wiedzy dla modeli LLM.

    **Wybierz tryb z menu po lewej stronie:**
    - **Prompt Manager**: Zarządzanie promptami i szablonami
    - **A/B Testing**: Porównanie dwóch wersji promptów z analizą reasoning
    - **KB Creator**: Generowanie snippetów bazy wiedzy z tekstów biznesowych
    """)

    # API Key status
    st.sidebar.title('⚙️ Konfiguracja')

    with st.sidebar:
        api_valid, api_message = check_api_key()

        if api_valid:
            st.success('✅ API Key skonfigurowany')
        else:
            st.error('❌ Problem z API Key')
            st.error(api_message)
            st.markdown("""
            **Jak skonfigurować:**
            1. Skopiuj `.env.example` do `.env`
            2. Dodaj swój `GEMINI_API_KEY`
            3. Zrestartuj aplikację

            Klucz API możesz uzyskać: [Google AI Studio](https://aistudio.google.com/apikey)
            """)

    # Instructions
    st.markdown('---')

    col1, col2 = st.columns(2)

    with col1:
        st.subheader('📝 Knowledge Base Creator')
        st.markdown("""
        **Automatyzacja kreacji materiałów KB:**
        - Wklejasz tekst biznesowy
        - Model przetwarza go na snippety Q&A
        - Dostajesz gotowe materiały do bazy wiedzy

        **Idealny dla:**
        - Dokumentacji produktów
        - Procedur biznesowych
        - FAQ i help articles
        - Materiałów szkoleniowych
        """)

    with col2:
        st.subheader('🔬 A/B Testing')
        st.markdown("""
        **Testowanie dwóch wersji promptów:**
        - Definiujesz prompt A i prompt B
        - Uruchamiasz N testów
        - Model reasoning analizuje wyniki
        - Dostajesz rekomendację + szczegółowy raport

        **Idealny dla:**
        - Optymalizacji promptów
        - Porównania stylów (formal vs casual)
        - Testowania różnych podejść
        - Data-driven prompt engineering
        """)

    # Quick Actions
    st.markdown('---')
    st.subheader('🚀 Quick Actions')
    st.markdown('Szybki dostęp do głównych funkcji:')

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button('📝 Prompt Manager', use_container_width=True, type='primary'):
            st.switch_page('pages/0_prompt_manager.py')
        st.caption('✨ Zarządzaj promptami, ładuj szablony')

    with col2:
        if st.button('🔬 A/B Testing', use_container_width=True):
            st.switch_page('pages/1_ab_testing.py')
        st.caption('⚖️ Porównaj dwie wersje promptów')

    with col3:
        if st.button('📚 KB Creator', use_container_width=True):
            st.switch_page('pages/2_kb_creator.py')
        st.caption('📄 Generuj Q&A z dokumentacji')

    # Quick start guide
    st.markdown('---')
    st.subheader('📖 Quick Start Guide')

    with st.expander('Jak zacząć?'):
        st.markdown("""
        ### 1. Upewnij się, że masz skonfigurowany API Key
        - Sprawdź status w lewym panelu
        - Jeśli potrzebujesz pomocy, zobacz dokumentację w README.md

        ### 2. (Opcjonalnie) Dostosuj prompty
        - Przejdź do **Prompt Manager**
        - Edytuj domyślne prompty lub ładuj szablony
        - Zapisz własne niestandardowe prompty

        ### 3. Wybierz tryb pracy
        - **A/B Testing** - porównaj dwie wersje promptów
        - **KB Creator** - przetworz dokumentację na Q&A

        ### 4. Postępuj zgodnie z instrukcjami na stronie
        - Każda strona ma prosty interfejs krok po kroku
        - Walidacja ostrzeże o potencjalnych problemach
        - Szacowanie kosztów API przed uruchomieniem

        ### 5. Analizuj wyniki
        - KB snippety możesz skopiować lub pobrać
        - Raporty A/B są zapisywane w folderze `reports/`
        - Dane surowe (CSV) znajdziesz w folderze `data/`
        """)

    # Footer
    st.markdown('---')
    st.markdown(
        """
    <div style='text-align: center; color: #666;'>
        <p>Powered by Google Gemini 2.0 Flash & 2.5 Pro</p>
        <p>Aby zobaczyć pełną dokumentację, sprawdź <code>README.md</code></p>
    </div>
    """,
        unsafe_allow_html=True,
    )


if __name__ == '__main__':
    main()
