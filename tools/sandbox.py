"""Hackathon-scope Python sandbox used by the Error Detective agent.

Public contract:
    run_code(code: str, timeout: int = 5) -> dict

The function never intentionally raises to its caller and always returns:
    {
        "ok": bool,
        "error_type": str | None,
        "lineno": int | None,
        "message": str | None,
        "traceback": str | None,
    }

This is NOT a hardened security boundary for public/untrusted production use.
It is intentionally a small, demo-safe implementation: syntax is checked in
process, while runtime execution happens in a separate Python process with a
hard timeout and basic dangerous-operation checks.
"""

from __future__ import annotations

import ast
import os
import re
import subprocess
import sys
import tempfile
from typing import Optional


BLOCKED_MODULES = {"os", "sys", "subprocess", "socket"}
BLOCKED_CALLS = {"open", "__import__"}


def _result(
    ok: bool,
    error_type=None,
    lineno=None,
    message=None,
    traceback_text=None,
    stdout=None,
):
    return {
        "ok": ok,
        "error_type": error_type,
        "lineno": lineno,
        "message": message,
        "traceback": traceback_text,
        "stdout": stdout,
    }


def _security_check(code: str) -> Optional[dict]:
    """Block a few obvious operations required by the hackathon specification."""
    try:
        tree = ast.parse(code, filename="<user_code>", mode="exec")
    except SyntaxError:
        # Syntax errors are handled earlier by compile().
        return None

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".", 1)[0]
                if root in BLOCKED_MODULES:
                    return _result(
                        False,
                        "SecurityError",
                        getattr(node, "lineno", None),
                        f"Import of '{root}' is blocked in the code sandbox.",
                    )

        if isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".", 1)[0]
            if root in BLOCKED_MODULES:
                return _result(
                    False,
                    "SecurityError",
                    getattr(node, "lineno", None),
                    f"Import from '{root}' is blocked in the code sandbox.",
                )

        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in BLOCKED_CALLS:
                return _result(
                    False,
                    "SecurityError",
                    getattr(node, "lineno", None),
                    f"Call to '{node.func.id}' is blocked in the code sandbox.",
                )

    return None


def _parse_runtime_error(stderr: str) -> tuple[Optional[str], Optional[int], Optional[str]]:
    """Extract exception type, last user-code line number, and message."""
    lines = [line.rstrip() for line in stderr.splitlines() if line.strip()]
    if not lines:
        return "RuntimeError", None, "The program exited with an error."

    # The last traceback frame belonging to our temporary user_code.py is the
    # most useful line number when nested calls are involved.
    line_matches = re.findall(r'File ".*?user_code\.py", line (\d+)', stderr)
    lineno = int(line_matches[-1]) if line_matches else None

    # Usually the final stderr line is like:
    #   IndexError: list index out of range
    last = lines[-1]
    match = re.match(r"([A-Za-z_][\w.]*)\s*:\s*(.*)", last)
    if match:
        error_type = match.group(1).split(".")[-1]
        message = match.group(2).strip() or last
        return error_type, lineno, message

    return "RuntimeError", lineno, last


def run_code(code: str, timeout: int = 5) -> dict:
    """Compile and execute Python code with a hard runtime timeout.

    Tier 1: compile() catches SyntaxError deterministically.
    Tier 2: a separate Python subprocess catches runtime exceptions.

    The function never intentionally propagates an exception to the caller.
    """
    try:
        if not isinstance(code, str) or not code.strip():
            return _result(False, "InputError", None, "No Python code was provided.")

        # ---------- Tier 1: deterministic syntax checking ----------
        try:
            compile(code, "<user_code>", "exec")
        except SyntaxError as exc:
            return _result(
                False,
                "SyntaxError",
                exc.lineno,
                exc.msg,
                None,
            )

        # ---------- Basic hackathon-scope safety check ----------
        security_problem = _security_check(code)
        if security_problem is not None:
            return security_problem

        # ---------- Tier 2: isolated runtime execution ----------
        # Use a temporary directory so the child's working directory contains
        # only the submitted file. Python -I enables isolated mode.
        with tempfile.TemporaryDirectory(prefix="coding_tutor_") as temp_dir:
            script_path = os.path.join(temp_dir, "user_code.py")
            with open(script_path, "w", encoding="utf-8") as handle:
                handle.write(code)

            try:
                completed = subprocess.run(
                    [sys.executable, "-I", script_path],
                    cwd=temp_dir,
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=timeout,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                return _result(
                    False,
                    "TimeoutError",
                    None,
                    f"Execution exceeded the {timeout}-second limit.",
                    None,
                )

            if completed.returncode == 0:
                return _result(
                    True,
                    None,
                    None,
                    None,
                    None,
                    completed.stdout.strip(),
                )

            error_type, lineno, message = _parse_runtime_error(completed.stderr)
            return _result(
                False,
                error_type,
                lineno,
                message,
                completed.stderr.strip() or None,
            )

    except Exception as exc:  # final guard: the graph must never go down
        return _result(
            False,
            "InternalSandboxError",
            None,
            f"Sandbox could not evaluate the code: {exc}",
            None,
        )
