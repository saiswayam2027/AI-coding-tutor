"""
OWNED BY M5. Exposes exactly one public function, get_context(). concept,
error_detective, and optimizer call ONLY this function for retrieval
grounding — they must never import chromadb (or any other vector store)
directly. Signature is frozen; only this file's internals changed.
"""

from config import MAX_REWRITES

_EMPTY_RESULT = {"context": "", "sources": [], "used_web_search": False}


def get_context(query: str, allow_web: bool = True) -> dict:
    """Returns {"context": str, "sources": list[dict], "used_web_search": bool}

    Never raises. On any failure, returns the empty-but-valid shape below so
    callers degrade gracefully instead of crashing.
    """
    try:
        return _run_pipeline(query, allow_web)
    except Exception as e:
        print(f"[knowledge] get_context failed, degrading to empty: {e}")
        return dict(_EMPTY_RESULT)


def _run_pipeline(query: str, allow_web: bool) -> dict:
    # Lazy imports: chromadb/sentence-transformers/langchain only load when
    # the real pipeline actually runs, so a broken dependency here can never
    # break an import of `knowledge` itself.
    from knowledge.grader import grade
    from knowledge.retriever import retrieve
    from knowledge.rewriter import rewrite
    from knowledge.synthesizer import synthesize
    from knowledge.websearch import web_search

    q = query
    docs = retrieve(q)
    result = grade(q, docs)
    grade_label = result["grade"]

    # Fast path (T7): sufficient on the first pass costs exactly one
    # retrieval + one grader call, no rewrite, no web search, no extra
    # latency. This is the sub-second branch the demo depends on.
    rewrite_count = 0
    if grade_label == "partial" and rewrite_count < MAX_REWRITES:
        q = rewrite(query)
        rewrite_count += 1
        docs = retrieve(q)
        result = grade(q, docs)
        grade_label = result["grade"]
        # rewrite_count is now == MAX_REWRITES; no path loops back here again.

    used_web = False
    web_results = []
    if allow_web and grade_label in ("insufficient", "partial"):
        # insufficient -> straight here. partial -> only after the one
        # rewrite retry above, never before. Either way this fires at most
        # once per call.
        web_results = web_search(q)
        used_web = True

    context, sources = synthesize(docs, web_results)
    return {"context": context, "sources": sources, "used_web_search": used_web}
