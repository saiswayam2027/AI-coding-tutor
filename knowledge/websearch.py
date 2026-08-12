"""
OWNED BY M5. Fires only when the orchestrator decides insufficient / partial
after rewrite. Tavily preferred; ddgs fallback wired unconditionally — test
it deliberately by breaking Tavily before demo, this is a known failure mode.
"""

from config import TAVILY_API_KEY


def web_search(query: str, max_results: int = 3) -> list[dict]:
    """Returns [{"text": snippet, "title": str, "url": str, "origin": "web"}, ...]"""
    try:
        if not TAVILY_API_KEY:
            raise RuntimeError("no TAVILY_API_KEY configured")
        return _tavily_search(query, max_results)
    except Exception as e:
        print(f"[websearch] Tavily failed ({e}), falling back to DuckDuckGo")
        try:
            return _ddg_search(query, max_results)
        except Exception as e2:
            print(f"[websearch] DuckDuckGo also failed: {e2}")
            return []


def _tavily_search(query: str, max_results: int) -> list[dict]:
    from tavily import TavilyClient

    client = TavilyClient(api_key=TAVILY_API_KEY)
    resp = client.search(query=f"python {query}", max_results=max_results)
    return [
        {
            "text": r.get("content", "")[:500],
            "title": r.get("title", "Web result"),
            "url": r.get("url", ""),
            "origin": "web",
        }
        for r in resp.get("results", [])
    ]


def _ddg_search(query: str, max_results: int) -> list[dict]:
    from ddgs import DDGS

    results = []
    with DDGS() as ddgs:
        for r in ddgs.text(f"python {query}", max_results=max_results):
            results.append({
                "text": r.get("body", "")[:500],
                "title": r.get("title", "Web result"),
                "url": r.get("href", ""),
                "origin": "web",
            })
    return results


if __name__ == "__main__":
    # Deliberately break Tavily before demo: temporarily blank TAVILY_API_KEY
    # in .env, rerun `python -m knowledge.websearch`, confirm ddgs still returns.
    import json
    print(json.dumps(web_search("pydantic v2 validators"), indent=2))
