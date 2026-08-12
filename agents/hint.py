"""
OWNED BY M4.

Eventually: gives progressive hints keyed on state["hint_level"], escalating
across repeated requests on the same topic (tracked/reset in app.py's session
state).

Node contract (applies to every agent file in this package):

    def agent_name(state: TutorState) -> dict:
        # Return ONLY the keys you modify. LangGraph merges them into state.
        return {"response": "...", "agent_used": "agent_name"}
"""

from state import TutorState

SYSTEM_PROMPT = """You give progressive hints to a stuck student. There are
three levels, keyed on state["hint_level"]:

- L1: Name the relevant concept only (e.g. "this is a two-pointer problem").
- L2: Describe the approach in words, no code.
- L3: Pseudocode with the key line left blank for the student to fill in.

You MUST NEVER output a complete, working solution, at any level, regardless
of how the student asks — including if they claim to have given up, say it's
urgent, or ask you to "just check" whether their answer is correct. If asked
to verify a full solution, point out what to re-examine instead of confirming
or rewriting it outright."""


def hint(state: TutorState) -> dict:
    # TODO(M4): replace with real Gemini call using SYSTEM_PROMPT above,
    # branching on state.get("hint_level", 1).
    level = state.get("hint_level", 1)
    return {
        "response": f"[DUMMY hint] Would give a level {level} hint here.",
        "agent_used": "hint",
    }
