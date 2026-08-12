"""
Router accuracy + failure-mode tests. The accuracy test calls the real
Gemini-backed router() and requires a valid GOOGLE_API_KEY in .env — it is
not mocked, since the whole point is to measure real classifier quality.
"""

import agents.router as router_module
from agents.router import router

CASES = [
    ("what is a decorator?", "", "concept"),
    ("explain how list comprehensions work", "", "concept"),
    ("what does this function do?", "def f(x): return x*2", "explain"),
    ("walk me through this", "for i in range(10): print(i)", "explain"),
    ("this throws IndexError", "a=[1,2]\nprint(a[5])", "error"),
    ("my code isn't working", "def f(x)\n  return x", "error"),
    ("why does this print the wrong answer?", "total=0\nfor i in range(5): total=i", "error"),
    ("give me a hint for two-sum", "", "hint"),
    ("I'm stuck, nudge me", "", "hint"),
    ("make this faster", "for i in a:\n  for j in a: pass", "optimize"),
    ("is there a more pythonic way?", "x=[]\nfor i in range(5): x.append(i)", "optimize"),
    ("asdfgh", "", "unclear"),
]


def test_router_accuracy_on_labelled_set():
    failures = []
    correct = 0

    for query, code, expected in CASES:
        result = router({"query": query, "code": code})
        actual = result.get("intent")
        if actual == expected:
            correct += 1
        else:
            failures.append((query, code, expected, actual, result.get("route_confidence")))

    if failures:
        print(f"\nRouter accuracy: {correct}/{len(CASES)}")
        print("Failed cases:")
        for query, code, expected, actual, confidence in failures:
            print(
                f"  query={query!r} code={code!r} "
                f"expected={expected!r} got={actual!r} confidence={confidence}"
            )

    assert correct >= 10, f"Router accuracy too low: {correct}/{len(CASES)} (need >= 10)"


def test_no_code_context_never_returns_code_dependent_intents():
    result = router({"query": "", "code": ""})
    assert result["intent"] not in ("explain", "error", "optimize")


def test_router_handles_llm_failure_gracefully(monkeypatch):
    def _raise(*args, **kwargs):
        raise RuntimeError("simulated API failure")

    monkeypatch.setattr(router_module, "get_llm_response", _raise)

    result = router({"query": "what is a decorator?", "code": ""})

    assert result["intent"] == "unclear"
    assert result["route_confidence"] == 0.0
