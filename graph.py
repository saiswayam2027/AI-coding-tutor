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

from langgraph.graph import END, StateGraph

from agents.concept import concept
from agents.error_detective import error_detective
from agents.explainer import explainer
from agents.hint import hint
from agents.optimizer import optimizer
from agents.router import router
from state import TutorState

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


def formatter(state: TutorState) -> dict:
    agent_used = state.get("agent_used", "unknown")
    used_web_search = state.get("used_web_search", False)
    footer = f"\n\n---\n_agent: {agent_used} | web_search: {used_web_search}_"
    return {"response": state.get("response", "") + footer}


def route_from_router(state: TutorState) -> str:
    return state.get("intent", "unclear")


def build_graph():
    graph = StateGraph(TutorState)

    graph.add_node("router", router)
    for name, fn in AGENT_NODES.items():
        graph.add_node(name, fn)
    graph.add_node("unclear", unclear_fallback)
    graph.add_node("formatter", formatter)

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
        result = app.invoke(sample)
        print(f"intent={result.get('intent')}")
        print(f"response={result.get('response')}")
        print("-" * 60)
