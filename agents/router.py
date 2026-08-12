"""
OWNED BY M1.

Gemini-based intent classifier. Reads state["query"] and state["code"] and
returns a strict-JSON intent + confidence score, defensively parsed so a bad
or missing LLM response degrades to "unclear" instead of raising.

Node contract (applies to every agent file in this package):

    def agent_name(state: TutorState) -> dict:
        # Return ONLY the keys you modify. LangGraph merges them into state.
        return {"response": "...", "agent_used": "agent_name"}
"""

import json

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from config import get_llm_response
from state import TutorState

VALID_INTENTS = {"concept", "explain", "error", "hint", "optimize", "unclear"}
CODE_DEPENDENT_INTENTS = {"explain", "error", "optimize"}
LOW_CONFIDENCE_THRESHOLD = 0.5

SYSTEM_PROMPT = """Classify the user's request into exactly one intent.

concept  - asking what something IS or how it works; no specific code to fix
explain  - has code, wants to understand what it does
error    - code is broken, throwing an error, or producing wrong output
hint     - working on a problem, wants guidance WITHOUT the solution
optimize - code works, wants it faster/cleaner/more Pythonic
unclear  - cannot determine

Return ONLY JSON: {"intent": "...", "confidence": 0.0-1.0}
No markdown fences, no explanation, no extra text."""

_CODE_INDICATOR_SUBSTRINGS = ("()", "def ", "==", "!=", "->", "[]", "{}", "    ", "\t", ";")


def _has_code_context(query: str, code: str) -> bool:
    if code.strip():
        return True
    return any(indicator in query for indicator in _CODE_INDICATOR_SUBSTRINGS)


def _strip_fences(raw: str) -> str:
    cleaned = raw.strip()
    if not cleaned.startswith("```"):
        return cleaned
    lines = cleaned.split("\n")
    lines = lines[1:]  # drop opening ``` or ```json line
    if lines and lines[-1].strip().startswith("```"):
        lines = lines[:-1]
    return "\n".join(lines).strip()


def _parse_router_response(raw: str) -> tuple[str, float]:
    try:
        data = json.loads(_strip_fences(raw))
        intent = data.get("intent")
        confidence = data.get("confidence")
        if intent not in VALID_INTENTS:
            return "unclear", 0.0
        if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
            return "unclear", 0.0
        confidence = float(confidence)
        if not (0.0 <= confidence <= 1.0):
            return "unclear", 0.0
        return intent, confidence
    except Exception:
        return "unclear", 0.0


def router(state: TutorState) -> dict:
    query = state.get("query") or ""
    code = state.get("code") or ""
    has_code_context = _has_code_context(query, code)

    try:
        prompt = f"User query: {query}\n\nCode (if any):\n{code if code.strip() else '(none provided)'}"
        raw = get_llm_response(prompt, system=SYSTEM_PROMPT)
    except Exception:
        return {"intent": "unclear", "route_confidence": 0.0}

    intent, confidence = _parse_router_response(raw)

    # Deterministic post-filter: explain/error/optimize require actual code,
    # so downgrade an impossible classification instead of trusting the LLM.
    if not has_code_context and intent in CODE_DEPENDENT_INTENTS:
        intent, confidence = "unclear", 0.0

    if confidence < LOW_CONFIDENCE_THRESHOLD:
        intent = "unclear"

    return {"intent": intent, "route_confidence": confidence}
