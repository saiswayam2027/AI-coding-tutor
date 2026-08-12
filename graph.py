"""
OWNED BY M1.

Intended final architecture (each teammate's piece is marked):

                              +----------+
                              |  router  |  (M1 -> agents/router.py)
                              +----------+
                                   |
                 +---------+-------+-------+---------+---------+
                 |         |       |       |         |         |
              concept   explain  error    hint    optimize  unclear
               (M2)       (M2)   (M3)     (M4)      (M4)    (inline fallback)
                 |         |       |       |         |         |
                 +---------+-------+-------+---------+---------+
                                   |
                              +-----------+
                              | formatter |  (M1, appends debug footer)
                              +-----------+
                                   |
                                  END

concept / error_detective / optimizer call knowledge.get_context() (M5) for
grounding. error_detective additionally calls tools.sandbox.run_code() (M3).
None of that exists yet at the graph-wiring level — this file just routes.
"""

import logging

from langgraph.graph import END, StateGraph

import config
from agents.concept import concept
from agents.error_detective import error_detective_agent as error_detective
from agents.explainer import explainer
from agents.hint import hint_node as hint
from agents.optimizer import optimizer_node as optimizer
from agents.router import router
from state import TutorState

logger = logging.getLogger(__name__)

RECURSION_LIMIT = 25

AGENT_NODES = {
    "concept": concept,
    "explain": explainer,
    "error": error_detective,
    "hint": hint,
    "optimize": optimizer,
}


def unclear_fallback(state: TutorState) -> dict:
    return {
        "response": (
            "I'm not sure what you're asking yet — could you share the code "
            "you're working on, an error message, or rephrase your question?"
        ),
        "agent_used": "unclear_fallback",
    }


def safe_node(name: str, fn):
    """Wrap a node so an exception inside it can't kill the whole invoke()
    call — it degrades to a visible error_fallback response instead."""

    def wrapped(state: TutorState) -> dict:
        try:
            return fn(state)
        except Exception:
            logger.exception("node '%s' raised", name)
            return {
                "response": "Something went wrong on my end — could you try rephrasing?",
                "agent_used": "error_fallback",
            }

    return wrapped


def _check_rewrite_invariant(state: TutorState) -> None:
    # No-op today (nothing writes rewrite_count until the knowledge subgraph
    # lands) but guards the invariant once it does: a "partial" grade should
    # trigger at most one rewrite-and-retry before falling through.
    rewrite_count = state.get("rewrite_count", 0)
    if rewrite_count > config.MAX_REWRITES:
        logger.warning(
            "rewrite_count invariant violated: %s > MAX_REWRITES=%s",
            rewrite_count,
            config.MAX_REWRITES,
        )


def formatter(state: TutorState) -> dict:
    _check_rewrite_invariant(state)
    agent_used = state.get("agent_used", "unknown")
    footer = f"\n\n---\n_Answered by: {agent_used}"
    if state.get("used_web_search"):
        footer += " (used web search)"
    footer += "_"
    return {"response": state.get("response", "") + footer}


def route_from_router(state: TutorState) -> str:
    return state.get("intent", "unclear")


def build_graph():
    graph = StateGraph(TutorState)

    graph.add_node("router", safe_node("router", router))
    for name, fn in AGENT_NODES.items():
        graph.add_node(name, safe_node(name, fn))
    graph.add_node("unclear", safe_node("unclear", unclear_fallback))
    graph.add_node("formatter", safe_node("formatter", formatter))

    graph.set_entry_point("router")

    graph.add_conditional_edges(
        "router",
        route_from_router,
        {
            "concept": "concept",
            "explain": "explain",
            "error": "error",
            "hint": "hint",
            "optimize": "optimize",
            "unclear": "unclear",
        },
    )

    for name in list(AGENT_NODES.keys()) + ["unclear"]:
        graph.add_edge(name, "formatter")

    graph.add_edge("formatter", END)

    return graph.compile()


app = build_graph()


def invoke_graph(state: TutorState) -> dict:
    """Invoke the compiled graph with a hard recursion-limit backstop.

    Prefer this over calling app.invoke() directly so any future accidental
    cycle fails fast instead of hanging.
    """
    return app.invoke(state, config={"recursion_limit": RECURSION_LIMIT})


if __name__ == "__main__":
    sample_inputs = [
        {"query": "what is a hash map?", "difficulty": "beginner"},
        {
            "query": "can you explain this code?",
            "code": "def add(a, b):\n    return a + b",
            "difficulty": "beginner",
        },
        {
            "query": "I got a traceback when running this",
            "code": "print(x)",
            "difficulty": "beginner",
        },
        {"query": "can you optimize this for speed?", "code": "for i in range(n): pass"},
    ]

    for sample in sample_inputs:
        result = invoke_graph(sample)
        print(f"intent={result.get('intent')}")
        print(f"response={result.get('response')}")
        print("-" * 60)
