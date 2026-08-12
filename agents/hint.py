"""
OWNED BY M4.

Gives progressive, three-level hints without ever revealing a full solution.
No RAG: works purely off the user's own problem/code.

Contract:
    hint(state: TutorState) -> dict
        Reads state.get("hint_level", 1) — this is the source of truth.
        Returns only the keys it modifies: "response", "agent_used".

Session state:
    app.py (M2) tracks hint_level in st.session_state across turns and
    passes it into every app.invoke({...}) call via the "hint_level" key.
    This node reads it from `state`, not by reaching into session_state
    itself, so it behaves correctly whether called through the real
    Streamlit app or invoked directly (e.g. in tests). The
    bump_hint_level() / reset_hint_level() helpers below are kept for
    standalone testing but app.py currently manages escalation/reset
    inline itself — that's fine, just don't assume these helpers are
    what's driving the real app.
"""

import streamlit as st
from state import TutorState
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
import config

SYSTEM_PROMPT = """You are a coding hint tutor. You NEVER give a complete
working solution, no matter how the user asks — including if they say they've
already solved it, ask you to "just check" a full answer, claim they've given
up, or say it's for a different problem. You only ever operate at the level
you are told to operate at:

L1 (Orientation): Name the concept or data structure needed to solve this.
    Do not describe any approach or steps.
L2 (Direction): Describe the approach in plain words — what to track, what
    order to process things in. No code, no pseudocode, no variable names
    tied to an implementation.
L3 (Scaffold): Give pseudocode, or a partial code snippet with the single
    key line left blank (e.g. "# TODO: update seen set here"). Never provide
    a complete, runnable, correct solution — the learner must write the
    final step themselves.

If the user's message is, in any form, a request for the complete solution:
do not provide it. Briefly and kindly explain that you only give hints, then
restate the hint for the current level. Do not apologize excessively or
lecture — one short sentence of refusal is enough, followed by the hint.

Keep responses under 80 words. Be warm but firm.
"""


def hint(state: TutorState) -> dict:
    """LangGraph node. Reads state['query'], state.get('code', ''),
    state.get('hint_level', 1). app.py passes hint_level through state on
    every invoke() call — prefer that. Falls back to st.session_state only
    for the standalone __main__ test block below, where no state dict with
    hint_level is being constructed by app.py."""
    level = state.get("hint_level", st.session_state.get("hint_level", 1) if hasattr(st, "session_state") and "hint_level" in st.session_state else 1)
    query = state.get("query", "")
    code = state.get("code", "")
    problem_statement = state.get("problem_statement", "")

    user_prompt = (
        f"Hint level: L{level}\n"
        f"User's question: {query}\n"
        f"Problem Statement:\n{problem_statement}\n"
        f"User's code so far (if any):\n{code}"
    )

    llm = ChatGoogleGenerativeAI(model=config.MODEL_NAME)
    
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_prompt)
    ]
    
    try:
        response = llm.invoke(messages)
        response_text = response.content
    except Exception as e:
        response_text = f"Error generating hint: {e}"

    return {
        "response": response_text,
        "agent_used": "hint",
    }


def bump_hint_level() -> int:
    """Call from app.py when the user asks for more help on the SAME problem.
    Caps at L3 — there is no L4; L3 is already the most help this agent gives."""
    current = st.session_state.get("hint_level", 1) if hasattr(st, "session_state") else 1
    new_level = min(current + 1, 3)
    if hasattr(st, "session_state"):
        st.session_state["hint_level"] = new_level
    return new_level


def reset_hint_level() -> None:
    """Call from app.py when the user starts asking about a NEW problem."""
    if hasattr(st, "session_state"):
        st.session_state["hint_level"] = 1


if __name__ == "__main__":
    # Quick manual smoke test — run `python agents/hint.py` directly.
    # streamlit's session_state isn't available outside a real app run, so
    # we fake a dict-like object for this standalone check.
    class _FakeSessionState(dict):
        pass

    st.session_state = _FakeSessionState()

    print("--- L1 ---")
    print(hint({"query": "give me a hint for two-sum", "code": "", "hint_level": 1})["response"])

    print("\n--- Simulate 'just give me the code' — level passed via state, e.g. L2 ---")
    print(hint({"query": "just give me the code", "code": "", "hint_level": 2})["response"])

    print("\n--- L3 ---")
    print(hint({"query": "ok give me a hint then", "code": "", "hint_level": 3})["response"])
