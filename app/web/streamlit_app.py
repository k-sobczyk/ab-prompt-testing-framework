"""
AB Prompt Testing Framework - Main Streamlit App
Simple interface for non-technical users.
"""

import streamlit as st
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.lib.gemini_client import GeminiClient


def check_api_key():
    """Check if API key is configured and valid."""
    try:
        client = GeminiClient()
        return True, "API key loaded successfully"
    except Exception as e:
        return False, str(e)


def main():
    """Main landing page."""
    st.set_page_config(
        page_title="AB Prompt Testing Framework",
        page_icon="🧪",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Header
    st.title("🧪 AB Prompt Testing Framework")
    st.markdown("""
    Framework do testowania A/B promptów oraz automatycznej kreacji materiałów do bazy wiedzy dla modeli LLM.

    **Wybierz tryb z menu po lewej stronie:**
    - **KB Creator**: Generowanie snippetów bazy wiedzy z tekstów biznesowych
    - **A/B Testing**: Porównanie dwóch wersji promptów z analizą reasoning
    """)

    # API Key status
    st.sidebar.title("⚙️ Konfiguracja")

    with st.sidebar:
        api_valid, api_message = check_api_key()

        if api_valid:
            st.success("✅ API Key skonfigurowany")
        else:
            st.error("❌ Problem z API Key")
            st.error(api_message)
            st.markdown("""
            **Jak skonfigurować:**
            1. Skopiuj `.env.example` do `.env`
            2. Dodaj swój `GEMINI_API_KEY`
            3. Zrestartuj aplikację

            Klucz API możesz uzyskać: [Google AI Studio](https://aistudio.google.com/apikey)
            """)

    # Instructions
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📝 Knowledge Base Creator")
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
        st.subheader("🔬 A/B Testing")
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

    # Quick start guide
    st.markdown("---")
    st.subheader("🚀 Quick Start")

    with st.expander("Jak zacząć?"):
        st.markdown("""
        ### 1. Upewnij się, że masz skonfigurowany API Key
        - Sprawdź status w lewym panelu
        - Jeśli potrzebujesz pomocy, zobacz dokumentację w README.md

        ### 2. Wybierz tryb pracy
        - **KB Creator** - jeśli chcesz przetworzyć dokumentację
        - **A/B Testing** - jeśli chcesz porównać prompty

        ### 3. Postępuj zgodnie z instrukcjami na stronie
        - Każda strona ma prosty interfejs krok po kroku
        - Wszystkie prompty możesz edytować
        - Wyniki są automatycznie zapisywane

        ### 4. Analizuj wyniki
        - KB snippety możesz skopiować lub pobrać
        - Raporty A/B są zapisywane w folderze `reports/`
        - Dane surowe (CSV) znajdziesz w folderze `data/`
        """)

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>Powered by Google Gemini 2.0 Flash & 2.5 Pro</p>
        <p>Aby zobaczyć pełną dokumentację, sprawdź <code>README.md</code></p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
