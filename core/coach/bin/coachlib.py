"""Shared helpers for AoC Coach scripts (Python 3.11+ stdlib only).

Two layouts:
- vendor mode: the scripts are copied into <repo>/.coach/bin/, so the repo is two levels up;
- plugin mode: the scripts run from the plugin or package (<engine>/core/coach/bin/), and the learner's
  repo is found from $AOC_COACH_PROJECT, $CLAUDE_PROJECT_DIR or the working directory (the nearest
  folder with .coach/config.toml). Outside an AoC repo, IN_PROJECT is False and hooks do nothing.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import tomllib

BIN = pathlib.Path(__file__).resolve().parent
VENDORED = BIN.parent.name == ".coach"
ENGINE = None if VENDORED else BIN.parents[2]  # plugin/package root (holds core/ and packs/)


def _find_project() -> pathlib.Path | None:
    if VENDORED:
        return BIN.parent.parent
    for env in ("AOC_COACH_PROJECT", "CLAUDE_PROJECT_DIR"):
        val = os.environ.get(env)
        if val and (pathlib.Path(val) / ".coach" / "config.toml").exists():
            return pathlib.Path(val).resolve()
    here = pathlib.Path.cwd().resolve()
    for d in (here, *here.parents):
        if (d / ".coach" / "config.toml").exists():
            return d
    return None


_FOUND = _find_project()
IN_PROJECT = _FOUND is not None
ROOT = _FOUND or pathlib.Path.cwd()
COACH = ROOT / ".coach"

STATE = COACH / "state.json"
POLICY = COACH / "policy.json"
CONFIG = COACH / "config.toml"
PACK = COACH / "pack"

DEFAULT_STATE = {"version": 1, "mode": "coach", "current": {"year": None, "day": None, "part": 1}, "days": {}}

TOGGLE_DEFAULTS = {
    "examples": False,
    "follow_up_questions": False,
    "visualize": "offer",
    "post_solve_review": "offer",
    "review_depth": "quick",
    "language_tips": "occasional",
    "stuck_nudge": False,
    "tests": "offer",
    "standards": "light",
}


class StateError(Exception):
    pass


def load_state(strict: bool = False) -> dict:
    """Return the state. A missing file means defaults. A corrupt file raises when strict."""
    if not STATE.exists():
        return json.loads(json.dumps(DEFAULT_STATE))
    try:
        data = json.loads(STATE.read_text(encoding="utf-8"))
        if data.get("mode") not in ("coach", "old-school"):
            raise ValueError("bad mode")
        data.setdefault("current", {"year": None, "day": None, "part": 1})
        data.setdefault("days", {})
        return data
    except (ValueError, OSError) as e:
        if strict:
            raise StateError(f".coach/state.json is unreadable ({e})") from e
        return json.loads(json.dumps(DEFAULT_STATE))


def save_state(state: dict) -> None:
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, STATE)


def load_config() -> dict:
    try:
        cfg = tomllib.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        cfg = {}
    toggles = dict(TOGGLE_DEFAULTS)
    toggles.update(cfg.get("toggles", {}))
    cfg["toggles"] = toggles
    cfg.setdefault("coach", {})
    return cfg


def load_policy() -> dict:
    try:
        return json.loads(POLICY.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {
            "protect_always": [".coach/state.json", ".coach/policy.json", ".coach/bin/**"],
            "solution_globs": [],
            "test_globs": [],
            "user_only": [r"coach\.py\s+(mode|set)\b"],
        }


def load_pack() -> dict:
    try:
        return tomllib.loads((PACK / "pack.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def day_key(year, day) -> str:
    return f"{int(year)}/{int(day):02d}"


# ---- globs: identical semantics in coach.ts (Pi) ----
# `**/` = zero or more directories, `**` = anything, `*` = anything but "/", `?` = one char, [..] = class.
_glob_cache: dict[str, re.Pattern] = {}


def glob_to_regex(glob: str) -> re.Pattern:
    if glob in _glob_cache:
        return _glob_cache[glob]
    i, out = 0, ""
    while i < len(glob):
        c = glob[i]
        if glob.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
            continue
        if glob.startswith("**", i):
            out += ".*"
            i += 2
            continue
        if c == "*":
            out += "[^/]*"
        elif c == "?":
            out += "[^/]"
        elif c == "[":
            j = glob.find("]", i)
            if j == -1:
                out += re.escape(c)
            else:
                out += "[" + glob[i + 1 : j].replace("\\", "\\\\") + "]"
                i = j
        else:
            out += re.escape(c)
        i += 1
    pat = re.compile("^" + out + "$")
    _glob_cache[glob] = pat
    return pat


def matches_any(path: str, globs) -> bool:
    return any(glob_to_regex(g).match(path) for g in globs)


def rel_to_root(path: str, cwd: str | None = None) -> str | None:
    """Repo-relative POSIX path, or None when the path is outside the repo."""
    p = pathlib.Path(os.path.expanduser(path))
    if not p.is_absolute():
        p = pathlib.Path(cwd or os.getcwd()) / p
    p = pathlib.Path(os.path.normpath(p))
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        try:  # symlinked roots (e.g. /private/tmp vs /tmp on macOS)
            return p.resolve().relative_to(ROOT.resolve()).as_posix()
        except (ValueError, OSError):
            return None


def fmt(template: str, year, day) -> str:
    return template.replace("{year}", str(year)).replace("{day2}", f"{int(day):02d}").replace("{day}", str(int(day)))
