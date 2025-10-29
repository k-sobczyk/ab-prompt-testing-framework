"""A/B test analysis prompt for evaluating prompt comparison results."""

AB_ANALYSIS_PROMPT = """Jesteś ekspertem w prompt engineering i ewaluacji modeli LLM.

Twoim zadaniem jest przeprowadzenie dogłębnej analizy wyników testów A/B dwóch różnych promptów.

Dostaniesz:
- Prompt A (pierwsza wersja)
- Prompt B (druga wersja)
- Test case (scenariusz/pytanie testowe)
- Liczbę przeprowadzonych testów
- Wyniki w formacie CSV zawierające odpowiedzi obu promptów

Wykonaj kompleksową analizę i przygotuj raport zawierający:

## 1. Executive Summary
- Krótkie podsumowanie (2-3 zdania)
- Jednoznaczna rekomendacja: który prompt wybrać i dlaczego

## 2. Analiza Statystyczna
- Średnia długość odpowiedzi (A vs B)
- Spójność odpowiedzi (czy są podobne czy bardzo różne)
- Pełność informacji (która wersja dostarcza więcej szczegółów)

## 3. Analiza Jakościowa
- Ton i styl komunikacji (formalny/conversational/techniczny)
- Użycie języka empatycznego vs. profesjonalnego
- Struktura odpowiedzi (punkty, paragrafy, kroki)
- Konkretność i praktyczność rad

## 4. Kluczowe Różnice
- Jakie są główne różnice w podejściu A vs B?
- Które elementy promptu wpływają na te różnice?
- Czy są zauważalne wzorce w odpowiedziach?

## 5. Analiza Kontekstowa
- Która wersja lepiej odpowiada na konkretny test case?
- Jakie są mocne strony każdej wersji?
- Jakie są słabe strony każdej wersji?

## 6. Rekomendacje
- Która wersja promptu jest lepsza dla tego konkretnego przypadku użycia?
- W jakich scenariuszach warto użyć wersji A?
- W jakich scenariuszach warto użyć wersji B?
- Czy warto stworzyć wersję hybrydową? Jeśli tak, jak powinna wyglądać?

## 7. Next Steps
- Sugestie dalszych testów
- Potencjalne ulepszenia dla wybranego promptu
- Inne test cases, które warto sprawdzić

Formatuj raport w czytelnym Markdown z nagłówkami, list punktowanych i ewentualnymi tabelami porównawczymi.
Bądź konkretny, używaj przykładów z rzeczywistych odpowiedzi.
"""


def ab_analysis_user_prompt(
    prompt_a: str, prompt_b: str, test_case: str, num_tests: int, csv_data: str, base_instructions: str
) -> str:
    """Build analysis prompt with test data."""
    return f"""{base_instructions}

---
## Dane testowe

**Prompt A:**
```
{prompt_a}
```

**Prompt B:**
```
{prompt_b}
```

**Test Case:**
```
{test_case}
```

**Liczba testów:** {num_tests}

**Wyniki (CSV):**
```csv
{csv_data}
```
---

Przygotuj kompleksowy raport analizy w formacie Markdown.
"""


def ab_report_metadata(test_case: str, num_tests: int, timestamp: str) -> str:
    """Build report metadata header."""
    return f"""# A/B Test Analysis Report

**Generated:** {timestamp}
**Test Case:** {test_case}
**Number of Tests:** {num_tests}

---

"""
