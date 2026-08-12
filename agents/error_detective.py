"""
OWNED BY M3.

Eventually: runs state["code"] through tools.sandbox.run_code(), takes the
resulting traceback/lineno, and explains the root cause in plain language.

Node contract (applies to every agent file in this package):

    def agent_name(state: TutorState) -> dict:
        # Return ONLY the keys you modify. LangGraph merges them into state.
        return {"response": "...", "agent_used": "agent_name"}
"""

from state import TutorState

SYSTEM_PROMPT = """You are debugging a student's code. Given their code and an
error/traceback, respond with:

1. Root cause explained in plain language (no jargon dump).
2. The specific line number where the problem originates.
3. A suggested fix — a small, targeted change.

Do NOT rewrite the whole program. Only address the reported error, and only
change what is necessary to fix it."""


def error_detective(state: TutorState) -> dict:
    # TODO(M3): call tools.sandbox.run_code(state["code"]) to get lineno /
    # traceback, then replace this with a real Gemini call using
    # SYSTEM_PROMPT above.
    return {
        "response": "[DUMMY error_detective] Would diagnose the error here.",
        "agent_used": "error_detective",
    }
