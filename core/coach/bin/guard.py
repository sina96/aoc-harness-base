#!/usr/bin/env python3
"""AoC Coach guard: a PreToolUse hook for Claude Code and Codex (same JSON contract).

  python3 .coach/bin/guard.py --harness claude|codex   < hook JSON on stdin

Allow: exit 0, no output. Deny: exit 0 with
  {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                          "permissionDecision": "deny", "permissionDecisionReason": "..."}}

The rules mirror .pi/extensions/coach.ts; keep the two in sync.
This is a tutoring guardrail, not a security boundary.
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, __import__("os").path.dirname(__file__))
import coachlib as lib  # noqa: E402

WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit", "apply_patch", "edit", "write"}
SHELL_TOOLS = {"Bash", "bash", "shell", "exec_command", "local_shell", "unified_exec"}
WRITE_MARKERS = re.compile(
    r"(?:^|[\s;&|(])(?:>>?|tee|sed\s+-i|perl\s+-[a-z]*i|cp|mv|rm|touch|truncate|dd|install|ln|rsync)(?=\s|$)"
    r"|[^\s<>&0-9]>>?|\b(?:open\([^)]*['\"][wa]|writeFile|write_text|WriteFile|fs\.write)"
)
PATCH_HEADER = re.compile(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$|^\*\*\* Move to: (.+)$", re.M)

MSG_STATE = (
    "AoC Coach: .coach state and scripts belong to the learner. They change modes and settings with ::mode / ::set."
)
MSG_OLD_SCHOOL = (
    "AoC Coach (old-school mode): puzzle source files are the learner's to write. "
    "Offer guidance at the current rung, put an L4 skeleton in a scratch file, or help with tests."
)
MSG_USER_ONLY = "AoC Coach: mode and settings changes are user-only (::mode, ::set)."
MSG_CORRUPT = (
    "AoC Coach: .coach/state.json is unreadable, so solution edits are paused. "
    "Ask the learner to fix it or run ::mode coach."
)


def decide(kind: str, paths: list[str], command: str, cwd: str | None) -> str | None:
    """Return a denial reason, or None to allow."""
    policy = lib.load_policy()
    try:
        state = lib.load_state(strict=True)
        corrupt = False
    except lib.StateError:
        state, corrupt = lib.load_state(), True
    old_school = state.get("mode") == "old-school"

    def check(rel: str) -> str | None:
        if lib.matches_any(rel, policy.get("protect_always", [])):
            return MSG_STATE
        is_solution = lib.matches_any(rel, policy.get("solution_globs", [])) and not lib.matches_any(
            rel, policy.get("test_globs", [])
        )
        if is_solution and corrupt:
            return MSG_CORRUPT
        if is_solution and old_school:
            return MSG_OLD_SCHOOL
        return None

    if kind == "write":
        for p in paths:
            rel = lib.rel_to_root(p, cwd)
            if rel is not None and (reason := check(rel)):
                return reason
        return None

    if kind == "shell":
        for pat in policy.get("user_only", []):
            if re.search(pat, command):
                return MSG_USER_ONLY
        if not WRITE_MARKERS.search(command):
            return None
        try:
            tokens = shlex.split(command, posix=True)
        except ValueError:
            tokens = command.split()
        for raw in tokens:
            tok = raw.lstrip("<>&|;(").rstrip(";)&|")
            if not tok or tok.startswith("-"):
                continue
            rel = lib.rel_to_root(tok, cwd)
            if rel is not None and (reason := check(rel)):
                return reason
    return None


def classify(tool: str, tin: dict) -> tuple[str, list[str], str]:
    if tool in SHELL_TOOLS:
        cmd = tin.get("command") or tin.get("cmd") or ""
        if isinstance(cmd, list):
            cmd = " ".join(cmd)
        if "*** Begin Patch" in cmd:  # Codex may route apply_patch through the shell tool
            return "write", [a or b for a, b in PATCH_HEADER.findall(cmd)], ""
        return "shell", [], str(cmd)
    if tool in WRITE_TOOLS or tool.startswith("apply_patch"):
        paths = [tin[k] for k in ("file_path", "notebook_path", "path") if isinstance(tin.get(k), str)]
        for v in tin.values():
            if isinstance(v, str) and "*** Begin Patch" in v:
                paths += [a or b for a, b in PATCH_HEADER.findall(v)]
        return "write", [p.strip() for p in paths], ""
    return "other", [], ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--harness", default="claude", help="claude|codex (same hook contract; kept for clarity in configs)"
    )
    ap.parse_args()
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    if not lib.IN_PROJECT:
        return 0  # outside an AoC repo the guard does nothing
    tool = str(event.get("tool_name", ""))
    tin = event.get("tool_input") or {}
    kind, paths, command = classify(tool, tin if isinstance(tin, dict) else {})
    if kind == "other":
        return 0
    reason = decide(kind, paths, command, event.get("cwd"))
    if reason:
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": reason,
                    }
                }
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
