#!/usr/bin/env python3
"""AoC Coach launcher (plugin mode). Runs the script of the same name from the installed plugin or package.

The engine is found from the hook environment, then .coach/.engine (written at every session start),
then a Pi project checkout, then the Claude Code and Codex plugin caches.
"""

import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
NAME = pathlib.Path(__file__).name


def candidates():
    for env in ("PLUGIN_ROOT", "CLAUDE_PLUGIN_ROOT"):
        if os.environ.get(env):
            yield pathlib.Path(os.environ[env])
    marker = ROOT / ".coach" / ".engine"
    if marker.exists():
        yield pathlib.Path(marker.read_text(encoding="utf-8").strip())
    yield from ROOT.glob(".pi/git/*/*/*")
    home = pathlib.Path.home()
    for pattern in (".claude/plugins/cache/aoc-coach/aoc-coach/*", ".codex/plugins/cache/aoc-coach/aoc-coach/*"):
        yield from sorted(home.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True)


for engine in candidates():
    target = engine / "core" / "coach" / "bin" / NAME
    if target.exists():
        os.environ["AOC_COACH_PROJECT"] = str(ROOT)
        os.execv(sys.executable, [sys.executable, str(target), *sys.argv[1:]])

sys.exit("AoC Coach: the plugin wasn't found. Start your agent once in this repo, or run the installer again.")
