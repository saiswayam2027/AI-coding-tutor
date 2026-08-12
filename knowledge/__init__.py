"""
OWNED BY M5.

Exposes exactly one public function, get_context(). concept, error_detective,
and optimizer call ONLY this function for retrieval grounding — they must
never import chromadb (or any other vector store) directly.
"""


def get_context(query: str, allow_web: bool = True) -> dict:
    """Returns {"context": str, "sources": list[dict], "used_web_search": bool}

    Never raises. On any failure, returns the empty-but-valid shape below so
    callers degrade gracefully instead of crashing.
    """
    try:
        # TODO(M5): replace with real Chroma retrieval + grading + optional
        # Tavily/ddgs web search fallback (see docs/architecture.md for the
        # planned adaptive RAG subgraph).
        return {
            "context": (
                "[DUMMY context] A Python list is a mutable, ordered "
                "collection that can hold mixed types and grows dynamically."
            ),
            "sources": [
                {
                    "title": "Python Docs: Data Structures",
                    "url": "https://docs.python.org/3/tutorial/datastructures.html",
                    "origin": "docs",
                }
            ],
            "used_web_search": False,
        }
    except Exception:
        return {"context": "", "sources": [], "used_web_search": False}
