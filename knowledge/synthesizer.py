"""
OWNED BY M5. Merges docs + web snippets into one clean context block.

Optimization: this is a pure string/dict merge, no LLM call. An LLM-based
synthesizer would add latency and a new failure point for something regex/
string logic already does reliably — save the LLM budget for grader/rewriter/
groundedness, where judgment is actually required.
"""


def synthesize(docs: list[dict], web_results: list[dict]) -> tuple[str, list[dict]]:
    """
    Returns (context: str, sources: list[dict]).
    sources items: {"title": str, "url": str, "origin": "docs"|"web"}
    """
    all_items = docs + web_results
    if not all_items:
        return "", []

    seen_urls = set()
    sources, parts = [], []

    for item in all_items:
        url = item.get("url", "")
        if url and url in seen_urls:
            continue
        text = item.get("text", "").strip()
        if not text:
            continue
        seen_urls.add(url)

        origin = item["origin"]
        title = item.get("title", "Untitled")
        parts.append(f"[{origin.upper()} - {title}]\n{text}")
        sources.append({"title": title, "url": url, "origin": origin})

    return "\n\n---\n\n".join(parts), sources
