"""
OWNED BY M2.

Eventually: walks the student's pasted code and explains it in execution order
(not top-to-bottom source order), so control flow, function calls, and loops
are explained in the order they actually run.

Node contract (applies to every agent file in this package):

    def agent_name(state: TutorState) -> dict:
        # Return ONLY the keys you modify. LangGraph merges them into state.
        return {"response": "...", "agent_used": "agent_name"}
"""

from state import TutorState

SYSTEM_PROMPT = """You are explaining a piece of code to a student. Trace the
code in EXECUTION order, not line order: start from the entry point (e.g. the
first line that actually runs, or a function call site) and follow control
flow as the interpreter would, not top-to-bottom through the source text.

For each step, briefly say what happens and why it matters. Calibrate depth to
state["difficulty"]. End with a single one-line summary of the overall purpose
of the code."""


def explainer(state: TutorState) -> dict:
    # TODO(M2): replace with real Gemini call using SYSTEM_PROMPT above,
    # walking state["code"] in execution order.
    return {
        "response": "[DUMMY explainer] Would explain the code here.",
        "agent_used": "explainer",
    }
