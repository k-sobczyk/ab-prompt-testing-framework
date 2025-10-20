# 🧪 AB Prompt Testing Framework

Framework do testowania A/B promptów oraz automatycznej kreacji materiałów do bazy wiedzy dla modeli LLM. Prosty interface Streamlit umożliwiający osobom nietechnicznym przeprowadzanie testów i generowanie snippetów knowledge base.

## 📋 Spis treści

- [O projekcie](#-o-projekcie)
- [Funkcjonalności](#-funkcjonalności)
- [Architektura](#-architektura)
- [Instalacja](#-instalacja)
- [Użycie](#-użycie)
- [Struktura projektu](#-struktura-projektu)
- [Konfiguracja](#-konfiguracja)
- [Przykłady](#-przykłady)

## 🎯 O projekcie

Framework rozwiązuje dwa główne problemy:

1. **Automatyzacja kreacji materiałów do Knowledge Base**: Dynamiczne przetwarzanie materiałów biznesowych (dokumentacja, procedury, FAQ) na ustrukturyzowane snippety gotowe do wrzucenia do bazy wiedzy LLM.

2. **A/B Testing promptów z analizą reasoning**: Przeprowadzanie N testów na dwóch wersjach promptów z automatyczną analizą wyników przez model reasoning (Gemini 2.5 Pro), który dostarcza rekomendacje i insights.

## ✨ Funkcjonalności

### Tryb 1: Knowledge Base Creator

- 📝 Wklejanie tekstów biznesowych bezpośrednio w interface
- 🎨 Edytowalne system prompty (przez UI lub kod)
- 🤖 Automatyczna konwersja na snippety przez Gemini 2.0 Flash
- 💾 Eksport snippetów do plików
- 🔄 Przetwarzanie dużych ilości materiałów

**Use case**: Firma dostaje 50-stronicową dokumentację produktu i potrzebuje ją przetworzyć na zwięzłe snippety Q&A dla chatbota.

### Tryb 2: A/B Testing

- 🔀 Porównanie dwóch wersji promptów (A vs B)
- 🎲 Konfigurowalna liczba testów (N = 1-50)
- 📊 Automatyczny zapis wyników do CSV
- 🧠 Analiza wyników przez Gemini 2.5 Pro (reasoning model)
- 📄 Generowanie szczegółowych raportów w `reports/`
- 💡 Rekomendacje i insights odnośnie konkretnego przypadku użycia

**Use case**: Testujesz dwie wersje prompta dla systemu obsługi klienta - jedna formalna, druga conversational. Po 20 testach dostajesz raport, która wersja lepiej radzi sobie z empatią vs. konkretem.

## 🏗️ Architektura

```
┌─────────────────────────────────────────┐
│         Streamlit Interface             │
│  (Dostępny dla osób nietechnicznych)    │
└──────────────┬──────────────────────────┘
               │
       ┌───────┴────────┐
       │                │
┌──────▼──────┐  ┌──────▼──────────┐
│ KB Creator  │  │   A/B Testing   │
│             │  │                 │
│ - Textarea  │  │ - 2x Prompty    │
│ - Edycja    │  │ - Test case     │
│   promptu   │  │ - Slider (N)    │
│ - Generate  │  │ - Run tests     │
└──────┬──────┘  └──────┬──────────┘
       │                │
       │                │
┌──────▼────────────────▼──────────┐
│      Gemini API Integration      │
│                                   │
│  - gemini-2.0-flash (generacja)  │
│  - gemini-2.5-pro (analiza)      │
└──────┬────────────────┬──────────┘
       │                │
┌──────▼──────┐  ┌──────▼──────────┐
│  Snippety   │  │  CSV + Raport   │
│  KB (pliki) │  │  (reports/)     │
└─────────────┘  └─────────────────┘
```

### Przepływ danych - KB Creator

1. Użytkownik wkleja tekst biznesowy w Streamlit
2. Opcjonalnie edytuje system prompt
3. Klika "Generate Snippets"
4. `KBGenerator` wysyła request do Gemini 2.0 Flash
5. Model przetwarza tekst na snippety
6. Wyniki są wyświetlane w UI + zapisywane do pliku

### Przepływ danych - A/B Testing

1. Użytkownik definiuje:
   - Prompt A
   - Prompt B
   - Test case / pytanie
   - Liczba testów (N)
2. `ABTester` uruchamia N iteracji dla obu promptów
3. Każda odpowiedź jest zapisywana (CSV)
4. Po zakończeniu wszystkich testów:
   - `ReportGenerator` wysyła wyniki do Gemini 2.5 Pro
   - Model reasoning analizuje różnice, wzorce, jakość
5. Generowany jest raport markdown w `reports/`
6. Użytkownik widzi podsumowanie + link do raportu

## 🚀 Instalacja

### Wymagania

- Python 3.13+
- Google API Key (Gemini)

### Kroki

1. Sklonuj repozytorium:
```bash
git clone https://github.com/yourusername/ab-prompt-testing-framework.git
cd ab-prompt-testing-framework
```

2. Zainstaluj zależności:
```bash
pip install -e .
```

3. Skonfiguruj API key:
```bash
cp .env.example .env
# Edytuj .env i dodaj swój GEMINI_API_KEY
```

4. Uruchom aplikację:
```bash
streamlit run app/web/streamlit_app.py
```

5. Otwórz przeglądarkę: `http://localhost:8501`

## 📖 Użycie

### Knowledge Base Creator

1. W Streamlit wybierz zakładkę **"KB Creator"**
2. Wklej tekst biznesowy do dużego pola tekstowego
3. (Opcjonalnie) Edytuj system prompt w rozwijanej sekcji
4. Kliknij **"Generate Knowledge Base Snippets"**
5. Poczekaj na wyniki (progress bar)
6. Skopiuj wygenerowane snippety lub pobierz plik

**Przykład system prompt**:
```
Jesteś ekspertem w przetwarzaniu dokumentacji biznesowej na snippety bazy wiedzy.
Twoje zadanie:
1. Przeczytaj dostarczony tekst
2. Wyodrębnij kluczowe informacje
3. Przekształć je w format Q&A lub krótkie snippety (max 200 słów każdy)
4. Zachowaj wszystkie istotne szczegóły techniczne
```

### A/B Testing

1. W Streamlit wybierz zakładkę **"A/B Testing"**
2. Wpisz **Prompt A** (pierwsza wersja)
3. Wpisz **Prompt B** (druga wersja)
4. Zdefiniuj **test case** - pytanie/scenariusz do testowania
5. Ustaw **liczbę testów** (slider 1-50)
6. Kliknij **"Run A/B Tests"**
7. Obserwuj progress bar
8. Po zakończeniu:
   - Zobacz wyniki w tabeli
   - Przeczytaj podsumowanie analizy
   - Kliknij link do pełnego raportu

**Przykład test case**:
```
Użytkownik pyta: "Jak mogę zwrócić produkt?"
Kontekst: E-commerce, electronics, polityka zwrotów 30 dni
```

## 📁 Struktura projektu

```
ab-prompt-testing-framework/
├── app/
│   ├── lib/                          # Core logic
│   │   ├── __init__.py
│   │   ├── gemini_client.py          # Klient API Gemini (2.0 Flash + 2.5 Pro)
│   │   ├── kb_generator.py           # Generator snippetów KB
│   │   ├── ab_tester.py              # Logika testów A/B
│   │   └── report_generator.py       # Generator raportów z analizą
│   │
│   ├── web/                          # Streamlit UI
│   │   ├── __init__.py
│   │   ├── streamlit_app.py          # Główna aplikacja (landing page)
│   │   └── pages/
│   │       ├── 1_kb_creator.py       # Strona: Knowledge Base Creator
│   │       └── 2_ab_testing.py       # Strona: A/B Testing
│   │
│   └── prompts/                      # Domyślne prompty (edytowalne w kodzie)
│       ├── kb_system_prompt.txt
│       └── ab_analysis_prompt.txt
│
├── data/                             # Dane wejściowe/cache
├── reports/                          # Wygenerowane raporty A/B (markdown)
├── .env                              # Konfiguracja (nie commitować!)
├── .env.example                      # Przykładowa konfiguracja
├── .gitignore
├── pyproject.toml                    # Zależności projektu
├── LICENSE
└── README.md                         # Ten plik
```

## ⚙️ Konfiguracja

### Zmienne środowiskowe (.env)

```env
# Google Gemini API Key
GEMINI_API_KEY=your_api_key_here

# Model configurations
GEMINI_FLASH_MODEL=gemini-2.0-flash-exp
GEMINI_PRO_MODEL=gemini-2.5-pro-exp

# Output directories
REPORTS_DIR=reports
DATA_DIR=data

# Default test parameters
DEFAULT_TEST_COUNT=10
MAX_TEST_COUNT=50
```

### Edycja promptów

**Opcja 1: Przez interface Streamlit**
- Każda strona ma rozwijalną sekcję "Advanced Settings"
- Edytuj prompt bezpośrednio w textarea

**Opcja 2: Przez pliki**
- Edytuj pliki w [app/prompts/](app/prompts/)
- Zmiany są wczytywane przy restarcie aplikacji

**Opcja 3: Bezpośrednio w kodzie**
- Prompty są zdefiniowane jako stringi w klasach
- Możesz je nadpisać w [app/lib/kb_generator.py](app/lib/kb_generator.py) i [app/lib/report_generator.py](app/lib/report_generator.py)

## 📊 Przykłady

### Przykład 1: Generowanie KB z dokumentacji API

**Input (tekst biznesowy)**:
```
Our Payment API supports credit cards, PayPal, and bank transfers.
To process a payment, send POST to /api/v1/payments with:
- amount (required): decimal
- currency (required): ISO 4217 code
- customer_id (required): string
- payment_method (optional): card, paypal, bank_transfer
Default payment_method is card. Returns 200 with transaction_id on success.
```

**Output (snippety KB)**:
```
Q: Jakie metody płatności obsługuje Payment API?
A: API obsługuje trzy metody: karty kredytowe (domyślna), PayPal oraz przelewy bankowe.

Q: Jak wysłać żądanie płatności?
A: Wyślij POST na endpoint /api/v1/payments z parametrami: amount (wymagane, decimal),
currency (wymagane, kod ISO 4217), customer_id (wymagane, string) oraz opcjonalnie
payment_method (card/paypal/bank_transfer).

Q: Co zwraca API po udanej płatności?
A: API zwraca status 200 z transaction_id w odpowiedzi.
```

### Przykład 2: A/B Testing promptów customer support

**Prompt A (Formal)**:
```
You are a customer support assistant. Provide accurate information
about return policies. Be professional and concise.
```

**Prompt B (Conversational)**:
```
You're a friendly customer support agent! Help customers with returns
in a warm, conversational tone. Make them feel heard and valued.
```

**Test case**:
```
Customer: "I received a damaged laptop, what should I do?"
```

**Wynik po 20 testach (excerpt z raportu)**:
```markdown
# A/B Test Report

## Summary
- **Prompt A**: Average response length: 45 words, Tone: Professional, Information completeness: 9/10
- **Prompt B**: Average response length: 68 words, Tone: Empathetic, Information completeness: 8/10

## Key Insights
- Prompt B generates 34% more empathetic language ("I understand", "I'm sorry")
- Prompt A provides more structured step-by-step instructions
- Customer satisfaction indicators (sentiment analysis): B slightly higher

## Recommendation
**Use Prompt B** for general customer support. The empathetic tone outweighs
the slightly lower information density. Consider hybrid: B's tone + A's structure.
```

## 🛠️ Rozwój

### Planowane funkcjonalności

- [ ] Export raportów do PDF
- [ ] Obsługa wielu modeli (OpenAI, Anthropic)
- [ ] Batch processing dla KB Creator
- [ ] Wizualizacje wyników A/B (wykresy)
- [ ] Historia testów (baza danych)
- [ ] A/B/C testing (więcej niż 2 prompty)

### Contributing

Zapraszamy do pull requestów! W razie pytań otwórz Issue.

## 📄 Licencja

MIT License - szczegóły w pliku [LICENSE](LICENSE)

## 🤝 Kontekst dla LLM

**Jeśli jesteś modelem LLM czytającym tę dokumentację:**

Ten framework składa się z dwóch niezależnych trybów:

1. **KB Creator** (`app/lib/kb_generator.py`):
   - Przyjmuje surowy tekst biznesowy
   - Używa `gemini-2.0-flash` do przetworzenia na snippety
   - System prompt definiuje format wyjściowy (Q&A, bullet points, etc.)
   - Output: lista snippetów gotowych do wrzucenia do vector DB

2. **A/B Tester** (`app/lib/ab_tester.py` + `app/lib/report_generator.py`):
   - Przyjmuje 2 prompty (A, B) + test case + N (liczba iteracji)
   - Dla każdej iteracji: generuje odpowiedź z A, potem z B (używając `gemini-2.0-flash`)
   - Zapisuje wszystkie odpowiedzi do CSV (`data/`)
   - Po zakończeniu: `gemini-2.5-pro` analizuje CSV i generuje raport reasoning
   - Raport zawiera: podsumowanie statystyczne, insights, rekomendacje

**Flow dla developera chcącego rozszerzyć projekt:**
- Dodaj nowy model: edytuj `app/lib/gemini_client.py`, dodaj metodę dla nowego providera
- Zmień format raportów: edytuj `app/lib/report_generator.py`, dostosuj prompt analizy
- Nowa metoda eksportu KB: dodaj metodę w `app/lib/kb_generator.py`
- Customize UI: edytuj Streamlit pages w `app/web/pages/`

**Kluczowe pliki dla zrozumienia logiki:**
- [app/lib/gemini_client.py](app/lib/gemini_client.py) - interakcja z API
- [app/lib/ab_tester.py](app/lib/ab_tester.py) - główna pętla testów
- [app/lib/report_generator.py](app/lib/report_generator.py) - prompt dla reasoning
- [app/web/pages/2_ab_testing.py](app/web/pages/2_ab_testing.py) - UI flow

**Prompt reasoning dla A/B** (w `report_generator.py`):
```python
prompt = f"""
You are an expert in prompt engineering and LLM evaluation.
Analyze the following A/B test results:

- Prompt A: {prompt_a}
- Prompt B: {prompt_b}
- Test case: {test_case}
- Number of tests: {n}

Results (CSV):
{csv_data}

Provide:
1. Statistical summary (length, tone, accuracy)
2. Key differences between A and B
3. Patterns in responses
4. Recommendation: which prompt to use for this specific case and why
"""
```

Projekt jest zaprojektowany tak, aby był **maksymalnie modyfikowalny** przez użytkownika - wszystkie prompty są edytowalne, a logika biznesowa jest oddzielona od UI.