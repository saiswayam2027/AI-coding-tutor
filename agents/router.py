"""
OWNED BY M1.

Eventually: an LLM classifier that reads state["query"] (and whether
state["code"] is present) and returns a strict-JSON intent + confidence score.

Node contract (applies to every agent file in this package):

    def agent_name(state: TutorState) -> dict:
        # Return ONLY the keys you modify. LangGraph merges them into state.
        return {"response": "...", "agent_used": "agent_name"}
"""

from state import TutorState

SYSTEM_PROMPT = """You are the routing agent for an AI coding tutor. Read the
student's query (and the code they pasted, if any) and classify it into
exactly one of these six intents:

- "concept": asking what something is or how it works in general
  (e.g. "what is a hash map?")
- "explain": wants a walkthrough of the specific code they pasted
- "error": has an error message, traceback, or says their code isn't working
- "hint": stuck on a problem and wants a nudge, not a full solution
- "optimize": wants their code to be faster, cleaner, or less complex
- "unclear": intent cannot be confidently determined from the input

Respond with STRICT JSON and nothing else, in this exact shape:
{"intent": "<one of the six intents above>", "confidence": <float 0.0-1.0>}

Do not include markdown fences, explanation, or any text outside the JSON
object."""


def router(state: TutorState) -> dict:
    query = (state.get("query") or "").lower()
    has_code = bool((state.get("code") or "").strip())

    # TODO(M1): replace this keyword heuristic with an LLM classifier that
    # calls SYSTEM_PROMPT above and parses the strict-JSON response.
    if any(kw in query for kw in ("error", "traceback", "not working", "doesn't work", "exception")):
        intent, confidence = "error", 0.82
    elif any(kw in query for kw in ("hint", "stuck", "nudge")):
        intent, confidence = "hint", 0.78
    elif any(kw in query for kw in ("optimize", "faster", "better", "efficient", "complexity")):
        intent, confidence = "optimize", 0.8
    elif any(kw in query for kw in ("what is", "explain the concept", "define", "concept of")):
        intent, confidence = "concept", 0.75
    elif has_code:
        intent, confidence = "explain", 0.7
    else:
        intent, confidence = "unclear", 0.3

    return {"intent": intent, "route_confidence": confidence}
