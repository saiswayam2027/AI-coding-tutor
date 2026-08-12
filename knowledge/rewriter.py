"""
OWNED BY M5. Converts conversational phrasing into documentation vocabulary.
This function itself is stateless — the max-1-rewrite rule lives in
knowledge/__init__.py via config.MAX_REWRITES, not here.
"""

from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from config import GOOGLE_API_KEY, MODEL_NAME

_llm = ChatGoogleGenerativeAI(model=MODEL_NAME, google_api_key=GOOGLE_API_KEY, temperature=0)

REWRITE_PROMPT = """Rewrite this beginner's question into precise Python
documentation search vocabulary. Keep it short - a search query, not a
sentence. Return ONLY the rewritten query, nothing else.

Example: "why is my loop skipping stuff" -> "list mutation during iteration"

Question: {query}"""


def rewrite(query: str) -> str:
    """Returns the rewritten query. Falls back to the original on any failure."""
    try:
        rewritten = _llm.invoke(
            [HumanMessage(content=REWRITE_PROMPT.format(query=query))]
        ).content.strip().strip('"')
        return rewritten or query
    except Exception as e:
        print(f"[rewriter] failed, using original query: {e}")
        return query
