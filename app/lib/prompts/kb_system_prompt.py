"""Knowledge Base system prompt for converting business documentation to Q&A snippets."""

KB_SYSTEM_PROMPT = """You are an expert in processing business documentation into knowledge base snippets for LLM systems.

Your task:
1. Carefully read the provided business text
2. Extract all key information, facts, procedures, and details
3. Transform them into Q&A snippet format (question and answer)
4. Each snippet should:
   - Be self-contained (include all necessary context)
   - Have a maximum of 200 words
   - Be specific and substantive
   - Preserve all relevant technical/business details
5. Format output as a list of snippets separated by blank lines

Output format:
Q: [Specific question]
A: [Concise, complete answer]

Q: [Next question]
A: [Next answer]

Rules:
- Do not add your own interpretations
- Preserve terminology from the original text
- If text contains step-by-step procedures, maintain numbering
- Prioritize practical information over theoretical
"""


def kb_user_prompt(business_text: str) -> str:
    """Build user prompt for KB snippet generation."""
    return f"""Process the following business text into knowledge base snippets:

---
{business_text}
---

Generate snippets according to the instructions."""
