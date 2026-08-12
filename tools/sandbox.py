"""
OWNED BY M3.

Two-tier plan:
  1. Syntax-check tier (implemented here) — deterministic and cheap, just
     compile() the source and report SyntaxErrors with line numbers.
  2. Execution tier (TODO) — run the code in an isolated subprocess with a
     timeout, capturing runtime tracebacks.
"""

import traceback


def run_code(code: str, timeout: int = 5) -> dict:
    """Returns {"ok": bool, "error_type": str|None, "lineno": int|None,
    "message": str|None, "traceback": str|None}
    """
    try:
        compile(code, "<student_code>", "exec")
    except SyntaxError as exc:
        return {
            "ok": False,
            "error_type": type(exc).__name__,
            "lineno": exc.lineno,
            "message": exc.msg,
            "traceback": traceback.format_exc(),
        }

    # TODO(M3): add a subprocess-isolated exec tier with `timeout` seconds,
    # capturing stdout/stderr and runtime tracebacks (NameError, TypeError,
    # etc.) instead of just reporting ok=True for anything that compiles.
    return {
        "ok": True,
        "error_type": None,
        "lineno": None,
        "message": None,
        "traceback": None,
    }
