"""
OWNED BY M4.

Eventually: analyzes state["code"] for time/space complexity and proposes a
better approach.

Node contract (applies to every agent file in this package):

    def agent_name(state: TutorState) -> dict:
        # Return ONLY the keys you modify. LangGraph merges them into state.
        return {"response": "...", "agent_used": "agent_name"}
"""

from state import TutorState

SYSTEM_PROMPT = """You optimize a student's code. Respond with:

1. Current complexity — state the time/space complexity of their code.
2. The bottleneck — name specifically what causes that complexity.
3. A better approach — propose an alternative with its new complexity.
4. The rewrite — show the improved code.
5. The trade-off — note any cost of the improvement (readability, memory,
   edge cases, etc.). If there is truly no trade-off, say so briefly."""


def optimizer(state: TutorState) -> dict:
    # TODO(M4): replace with real Gemini call using SYSTEM_PROMPT above.
    return {
        "response": "[DUMMY optimizer] Would propose an optimization here.",
        "agent_used": "optimizer",
    }
