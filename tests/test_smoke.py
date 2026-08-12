"""
Smoke tests. These pass with dummy agents and must keep passing once real
LLM/RAG logic lands — they check contracts (shapes, routing, non-crashing),
not response content.
"""

from graph import app
from knowledge import get_context
from tools.sandbox import run_code

EXPECTED_AGENT_FOR_INTENT = {
    "concept": "concept",
    "explain": "explainer",
    "error": "error_detective",
    "hint": "hint",
    "optimize": "optimizer",
    "unclear": "unclear_fallback",
}

SAMPLE_INPUT_FOR_INTENT = {
    "concept": {"query": "what is a hash map?"},
    "explain": {"query": "can you walk me through this", "code": "x = 1\nprint(x)"},
    "error": {"query": "I got a traceback, not working", "code": "print(x)"},
    "hint": {"query": "I'm stuck, can I get a hint?"},
    "optimize": {"query": "can you make this faster?", "code": "for i in range(n): pass"},
    "unclear": {"query": "hmm"},
}


def test_graph_compiles():
    assert app is not None


def test_each_intent_routes_to_expected_agent():
    for intent, sample in SAMPLE_INPUT_FOR_INTENT.items():
        result = app.invoke(sample)
        assert result["intent"] == intent
        assert result["agent_used"] == EXPECTED_AGENT_FOR_INTENT[intent]


def test_response_is_always_nonempty_string():
    for sample in SAMPLE_INPUT_FOR_INTENT.values():
        result = app.invoke(sample)
        assert isinstance(result["response"], str)
        assert len(result["response"]) > 0


def test_get_context_returns_required_keys():
    context = get_context("what is a list?")
    assert "context" in context
    assert "sources" in context
    assert "used_web_search" in context


def test_run_code_reports_lineno_for_syntax_error():
    result = run_code("def f(x)\n  return x")
    assert result["ok"] is False
    assert result["lineno"] == 1


def test_rewrite_count_never_exceeds_one():
    for sample in SAMPLE_INPUT_FOR_INTENT.values():
        result = app.invoke(sample)
        assert result.get("rewrite_count", 0) <= 1
