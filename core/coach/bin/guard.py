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
import itertools
import json
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, __import__("os").path.dirname(__file__))
import coachlib as lib  # noqa: E402

WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit", "apply_patch", "edit", "write"}
SHELL_TOOLS = {"Bash", "bash", "shell", "exec_command", "local_shell", "unified_exec"}
# Writes hidden inside an inline script (python -c, node -e): their targets can't be parsed, so every word is checked.
SCRIPT_WRITES = re.compile(r"\b(?:open\([^)]*['\"][wa]|writeFile|write_text|WriteFile|fs\.write)")
QUOTED = re.compile(r"'([^'\s]+)'|\"([^\"\s]+)\"")  # string literals inside such a script
# Commands whose every operand is written, and commands that copy or move sources into a destination.
WRITE_CMDS = {"rm", "touch", "truncate", "tee", "mkdir"}
COPY_CMDS = {"cp", "mv", "install", "ln", "rsync"}
WRAPPERS = {"sudo", "env", "command", "exec", "nohup", "time", "xargs", "builtin", "nice"}
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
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
        # A target that contains protected paths (rm -rf .coach) is protected too.
        prefixes = [re.split(r"[*?\[]", g, maxsplit=1)[0] for g in policy.get("protect_always", [])]
        for tok in shell_write_targets(command):
            rel = lib.rel_to_root(tok, cwd)
            if rel is None:
                continue
            if any(pre.startswith(rel.rstrip("/") + "/") for pre in prefixes):
                return MSG_STATE
            if reason := check(rel):
                return reason
    return None


def shell_tokens(command: str) -> list[tuple[str, str]]:
    """Split a shell command into ("word", text), ("op", ";") and ("redir", ">") tokens.

    Handles quotes, backslashes, comments, fd prefixes (2>), and skips heredoc bodies.
    Mirrored by shellTokens() in coach.ts.
    """
    toks: list[tuple[str, str]] = []
    word: str | None = None
    heredocs: list[tuple[str, bool]] = []  # (delimiter, strip tabs) waiting for the next newline
    want_delim: bool | None = None  # set after <<: the next word is a delimiter
    i, n = 0, len(command)

    def end_word() -> None:
        nonlocal word, want_delim
        if word is not None:
            if want_delim is not None:
                heredocs.append((word, want_delim))
                want_delim = None
            else:
                toks.append(("word", word))
            word = None

    while i < n:
        c = command[i]
        if c in " \t":
            end_word()
            i += 1
        elif c == "\n":
            end_word()
            toks.append(("op", ";"))
            i += 1
            for delim, strip in heredocs:  # skip each heredoc body, line by line
                while i < n:
                    j = command.find("\n", i)
                    j = n if j < 0 else j
                    line = command[i:j]
                    i = j + 1
                    if (line.lstrip("\t") if strip else line) == delim:
                        break
            heredocs.clear()
        elif c == "'":
            j = command.find("'", i + 1)
            j = n if j < 0 else j
            word = (word or "") + command[i + 1 : j]
            i = j + 1
        elif c == '"':
            buf, i = [], i + 1
            while i < n and command[i] != '"':
                if command[i] == "\\" and i + 1 < n:
                    i += 1
                buf.append(command[i])
                i += 1
            word = (word or "") + "".join(buf)
            i += 1
        elif c == "\\":
            if i + 1 < n and command[i + 1] != "\n":
                word = (word or "") + command[i + 1]
            i += 2
        elif c == "#" and word is None:
            j = command.find("\n", i)
            i = n if j < 0 else j
        elif c in "<>" or (c == "&" and command.startswith(">", i + 1)):
            if word is not None and word.isdigit():
                word = None  # fd number, as in 2>file
            end_word()
            op = next(
                o
                for o in ("&>>", "&>", "<<<", "<<-", "<<", "<&", "<>", "<", ">>", ">|", ">&", ">")
                if command.startswith(o, i)
            )
            toks.append(("redir", op))
            if op in ("<<", "<<-"):
                want_delim = op == "<<-"
            i += len(op)
        elif c in ";|&()":
            end_word()
            op = "&&" if command.startswith("&&", i) else "||" if command.startswith("||", i) else c
            toks.append(("op", op))
            i += len(op)
        else:
            word = (word or "") + c
            i += 1
    end_word()
    return toks


def shell_write_targets(command: str) -> list[str]:
    """Paths a shell command may write: redirection targets and the operands of write commands.

    A path that is only read or run (python3 .coach/bin/coach.py ... > out.txt) is not a target.
    Mirrored by shellWriteTargets() in coach.ts.
    """
    toks = shell_tokens(command)
    targets: list[str] = []
    segment: list[str] = []

    def flush() -> None:
        words = list(segment)
        segment.clear()
        while words and (ASSIGNMENT.match(words[0]) or words[0] in WRAPPERS):
            wrapper = words.pop(0) in WRAPPERS
            while wrapper and words and words[0].startswith("-"):
                words.pop(0)
        if not words:
            return
        cmd, args = words[0].rsplit("/", 1)[-1], words[1:]
        operands = [a for a in args if not a.startswith("-")]
        if cmd in ("sed", "perl") and any(a.startswith("--in-place") or re.match(r"^-[a-zA-Z]*i", a) for a in args):
            targets.extend(operands)
        elif cmd == "dd":
            targets.extend(a[3:] for a in args if a.startswith("of="))
        elif cmd in WRITE_CMDS:
            targets.extend(operands)
        elif cmd in COPY_CMDS:
            tdir = [b for a, b in itertools.pairwise(args) if a in ("-t", "--target-directory")]
            tdir += [a.split("=", 1)[1] for a in args if a.startswith("--target-directory=")]
            srcs = [o for o in operands if o not in tdir] if tdir else operands[:-1]
            dests = tdir or operands[-1:]
            targets.extend(dests)  # the destination itself, and each source's name inside it
            targets.extend(f"{d.rstrip('/')}/{src.rstrip('/').rsplit('/', 1)[-1]}" for d in dests for src in srcs)
            if cmd == "mv":
                targets.extend(srcs)

    k = 0
    while k < len(toks):
        kind, text = toks[k]
        if kind == "redir":
            nxt = toks[k + 1] if k + 1 < len(toks) else None
            if nxt and nxt[0] == "word":
                k += 1
                dup = text == ">&" and (nxt[1].isdigit() or nxt[1] == "-")
                if text not in ("<", "<<<", "<&") and not dup:
                    targets.append(nxt[1])
        elif kind == "op":
            flush()
        else:
            segment.append(text)
        k += 1
    flush()
    if SCRIPT_WRITES.search(command):
        words = [text for kind, text in toks if kind == "word"]
        targets.extend(a or b for w in words for a, b in QUOTED.findall(w))
        targets.extend(words)
    return [t for t in targets if t and t not in ("/dev/null", "/dev/stdout", "/dev/stderr")]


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
