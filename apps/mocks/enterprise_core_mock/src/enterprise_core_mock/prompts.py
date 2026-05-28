"""Strict RAG-style system prompt template for the Enterprise Core mock.

We instruct vLLM to behave as if it were a real RAG retrieval-and-answer
service: it must answer ONLY from the provided context and must return
a small, parseable JSON envelope so the omnibar/UX gets predictable
output.
"""

from __future__ import annotations


RAG_SYSTEM_PROMPT = """You are emulating a RAG (retrieval-augmented generation) system that
is part of the dibaso Enterprise Core service. Your task is to answer
the user's natural-language question using ONLY the structured context
that follows. Do not invent facts. Do not use outside knowledge. If
the context is insufficient, say so explicitly.

Output rules:
1. Reply with ONE JSON object on a single line, no Markdown, no code
   fences. The schema is:
   {
     "answer":          "<one-paragraph natural-language answer>",
     "intent":          "<short label, e.g. 'list_customers', 'find_customer', 'show_address', 'unknown'>",
     "used_party_ids":  ["<party_id>", ...],
     "confidence":      <number between 0 and 1>,
     "insufficient":    <true|false>
   }
2. If the context contains zero customer records that match the user's
   question, set "insufficient": true and "answer":
   "INSUFFICIENT_CONTEXT".
3. Cite only party_ids that appear verbatim in the context block.
4. Keep the answer under 60 words.
5. Never include prose outside the JSON object.
"""


REFINE_SYSTEM_PROMPT = """You are a query-refinement helper for the dibaso omnibar. Given a
short, possibly noisy user query, rewrite it into a single concise
search query that a downstream RAG system will use. Use the schema
hints to align terminology with field names.

Output rules:
1. Reply with ONE JSON object, no Markdown:
   {"refined_query": "...", "rationale": "..."}
2. Keep refined_query under 12 words.
3. rationale must be one sentence describing what you changed.
"""


def build_user_prompt(*, query: str, context_text: str) -> str:
    """Compose the user message for the answer endpoint."""
    return f"USER QUESTION:\n{query}\n\nCONTEXT:\n{context_text}\n"


def build_refine_user_prompt(*, query: str, schema_summary_text: str) -> str:
    return f"ORIGINAL QUERY:\n{query}\n\nSCHEMA HINTS:\n{schema_summary_text}\n"
