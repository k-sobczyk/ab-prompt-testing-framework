"""
Knowledge Base Creator Page
Converts business text into KB snippets.
"""

import streamlit as st
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from app.lib.gemini_client import GeminiClient
from app.lib.kb_generator import KBGenerator


def load_default_prompt():
    """Load default system prompt."""
    prompt_path = Path(__file__).parent.parent.parent / "prompts" / "kb_system_prompt.txt"
    try:
        with open(prompt_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return "Przekształć tekst na snippety Q&A."


def main():
    """KB Creator page."""
    st.set_page_config(
        page_title="KB Creator",
        page_icon="📝",
        layout="wide"
    )

    st.title("📝 Knowledge Base Creator")
    st.markdown("""
    Automatyczna konwersja tekstów biznesowych na snippety bazy wiedzy.
    """)

    # Initialize session state
    if "kb_snippets" not in st.session_state:
        st.session_state.kb_snippets = None
    if "kb_file_path" not in st.session_state:
        st.session_state.kb_file_path = None

    # Sidebar for settings
    with st.sidebar:
        st.subheader("⚙️ Ustawienia")

        # Temperature slider
        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            help="Niższa wartość = bardziej deterministyczne wyniki"
        )

        # Auto-save option
        auto_save = st.checkbox(
            "Auto-save wyników",
            value=True,
            help="Automatycznie zapisuj snippety do pliku"
        )

        st.markdown("---")
        st.info("""
        **Wskazówki:**
        - Wklej kompletny tekst biznesowy
        - Im więcej kontekstu, tym lepsze snippety
        - Możesz edytować system prompt poniżej
        """)

    # Main content area
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("📄 Input: Tekst biznesowy")

        # Business text input
        business_text = st.text_area(
            "Wklej tutaj tekst do przetworzenia:",
            height=300,
            placeholder="""Przykład:
Nasza firma oferuje usługi cloud computing. Klienci mogą wybrać między trzema planami:
- Basic ($10/miesiąc, 10GB storage)
- Pro ($30/miesiąc, 100GB storage, priority support)
- Enterprise (custom pricing, unlimited storage, dedicated account manager)

Aby zmienić plan, zaloguj się do panelu i kliknij "Change Plan"...
            """,
            help="Tekst może zawierać dokumentację, procedury, FAQ, itp."
        )

        # System prompt customization
        with st.expander("🎨 Edytuj System Prompt (Advanced)"):
            default_prompt = load_default_prompt()
            system_prompt = st.text_area(
                "System Prompt:",
                value=default_prompt,
                height=200,
                help="Możesz dostosować instrukcje dla modelu"
            )
        else:
            system_prompt = None  # Use default

        # Generate button
        generate_btn = st.button(
            "🚀 Generate Knowledge Base Snippets",
            type="primary",
            use_container_width=True,
            disabled=not business_text.strip()
        )

    with col2:
        st.subheader("✨ Output: Snippety KB")

        if generate_btn and business_text.strip():
            try:
                # Create generator
                with st.spinner("Łączenie z Gemini API..."):
                    client = GeminiClient()
                    generator = KBGenerator(client=client)

                # Generate snippets
                with st.spinner("Generowanie snippetów... To może potrwać chwilę."):
                    snippets = generator.generate_snippets(
                        business_text=business_text,
                        system_prompt=system_prompt if system_prompt else None,
                        temperature=temperature
                    )

                    st.session_state.kb_snippets = snippets

                    # Auto-save if enabled
                    if auto_save:
                        file_path = generator.save_snippets(snippets)
                        st.session_state.kb_file_path = file_path

                st.success("✅ Snippety wygenerowane pomyślnie!")

            except Exception as e:
                st.error(f"❌ Błąd podczas generowania: {str(e)}")

        # Display results
        if st.session_state.kb_snippets:
            # Show snippets
            st.markdown("**Wygenerowane snippety:**")
            st.text_area(
                "Wyniki (możesz skopiować):",
                value=st.session_state.kb_snippets,
                height=400,
                key="snippets_display"
            )

            # Download button
            st.download_button(
                label="💾 Pobierz jako plik .txt",
                data=st.session_state.kb_snippets,
                file_name="kb_snippets.txt",
                mime="text/plain",
                use_container_width=True
            )

            # Show saved file info
            if st.session_state.kb_file_path:
                st.info(f"📁 Zapisano do: `{st.session_state.kb_file_path}`")

            # Clear button
            if st.button("🗑️ Wyczyść wyniki", use_container_width=True):
                st.session_state.kb_snippets = None
                st.session_state.kb_file_path = None
                st.rerun()

        else:
            st.info("👈 Wklej tekst biznesowy po lewej i kliknij 'Generate' aby rozpocząć")

    # Instructions
    st.markdown("---")
    with st.expander("📖 Jak używać KB Creator?"):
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


if __name__ == "__main__":
    main()
