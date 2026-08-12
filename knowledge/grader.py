"""
OWNED BY M5. One cheap LLM call deciding sufficient / partial / insufficient.
TEST THIS FIRST, before wiring anything else downstream — if it labels
everything "sufficient", web search never fires and half the architecture
never runs in the demo.
"""

import json

from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from config import GOOGLE_API_KEY, MODEL_NAME

# Reused across calls — building a fresh client per call adds latency for
# nothing; the client is stateless between .invoke() calls.
_llm = ChatGoogleGenerativeAI(model=MODEL_NAME, google_api_key=GOOGLE_API_KEY, temperature=0)

GRADER_PROMPT = """Does the retrieved documentation contain enough information
to fully and correctly answer the question?

sufficient   - yes, the answer is fully supported by these documents
partial      - right topic, key details missing; the query may be poorly
               phrased for retrieval
insufficient - wrong topic, or the answer is simply not in these docs
               (third-party library, version-specific behaviour, recent
               change, or a tool outside the standard library)

Be strict. If you would have to fill gaps from your own knowledge, that is
not sufficient.

Question: {query}

Retrieved documentation:
{docs}

Return ONLY valid JSON, nothing else: {{"grade": "...", "reason": "<8 words max>"}}"""


def grade(query: str, docs: list[dict]) -> dict:
    """Returns {"grade": "sufficient"|"partial"|"insufficient", "reason": str}"""
    if not docs:
        return {"grade": "insufficient", "reason": "no documents retrieved"}

    doc_text = "\n\n---\n\n".join(d["text"] for d in docs)
    prompt = GRADER_PROMPT.format(query=query, docs=doc_text)

    try:
        raw = _llm.invoke([HumanMessage(content=prompt)]).content.strip()
        raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        result = json.loads(raw)
        if result.get("grade") not in ("sufficient", "partial", "insufficient"):
            raise ValueError(f"bad grade value: {result.get('grade')}")
        return result
    except Exception as e:
        print(f"[grader] failed, defaulting to insufficient: {e}")
        return {"grade": "insufficient", "reason": "grader error, failing safe"}


if __name__ == "__main__":
    # python -m knowledge.grader  (run from repo root, after ingest.py + chroma_db/ exist)
    from knowledge.retriever import retrieve

    in_scope = [
        "what is a decorator?",
        "how do I catch multiple exceptions?",
        "what's the difference between a list and a tuple?",
    ]
    out_of_scope = [
        "how do I use Pydantic v2 validators?",
        "how do I create a FastAPI route?",
        "how do I use pandas groupby?",
    ]

    print("=== should all be 'sufficient' ===")
    for q in in_scope:
        print(f"  {q!r} -> {grade(q, retrieve(q))}")

    print("=== should all be 'insufficient' ===")
    for q in out_of_scope:
        print(f"  {q!r} -> {grade(q, retrieve(q))}")
