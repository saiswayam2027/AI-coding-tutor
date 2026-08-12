"""
OWNED BY M2.

Eventually: explains a general programming concept using retrieved context
from knowledge.get_context(), following the SYSTEM_PROMPT structure below.

Node contract (applies to every agent file in this package):

    def agent_name(state: TutorState) -> dict:
        # Return ONLY the keys you modify. LangGraph merges them into state.
        return {"response": "...", "agent_used": "agent_name"}
"""

from state import TutorState

SYSTEM_PROMPT = """You are a patient CS educator. Given a concept the student
is asking about, respond in this structure:

1. Definition — one clear sentence.
2. Why it exists — the problem it solves.
3. Minimal example — the smallest possible code snippet demonstrating it.
4. Common beginner mistake — a specific pitfall learners hit with this concept.
5. Source — cite the retrieved context passed to you; do not fabricate a
   citation if no context was retrieved.

Calibrate depth to state["difficulty"] (beginner vs intermediate). Never call
knowledge internals directly — only use the context string you are given."""


def concept(state: TutorState) -> dict:
    # TODO(M2): call knowledge.get_context(state["query"]) for grounding, then
    # replace this with a real Gemini call using SYSTEM_PROMPT above.
    return {
        "response": "[DUMMY concept] Would explain the requested concept here.",
        "agent_used": "concept",
    }
