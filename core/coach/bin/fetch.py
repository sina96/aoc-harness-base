#!/usr/bin/env python3
"""Fetch a puzzle input, only when the learner asks for it. Python 3 stdlib only.

  python3 .coach/bin/fetch.py YEAR DAY

- Session cookie: $ADVENT_OF_CODE_SESSION or ~/.adventofcode.session (never stored in the repo or printed).
- Caches forever: if inputs/YEAR/dayDD.txt exists, nothing is requested.
- Sends a descriptive User-Agent ([fetch] user_agent in .coach/config.toml).
- At most one request per 15 seconds from this repo.
Puzzle text is not fetched: open the puzzle in a browser, or paste it into the chat.
"""

from __future__ import annotations

import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(__file__))
import coachlib as lib  # noqa: E402

MIN_INTERVAL = 15
DEFAULT_UA = "aoc-coach (github.com/sina96/aoc-harness-base; manual, cached fetch of the learner's own input)"


def cookie() -> str | None:
    if os.environ.get("ADVENT_OF_CODE_SESSION"):
        return os.environ["ADVENT_OF_CODE_SESSION"].strip()
    f = pathlib.Path(os.path.expanduser("~/.adventofcode.session"))
    return f.read_text(encoding="utf-8").strip() if f.exists() else None


def main(argv: list[str]) -> int:
    if len(argv) != 2 or not all(a.isdigit() for a in argv):
        print(__doc__)
        return 2
    if not lib.IN_PROJECT:
        print("Not inside an AoC Coach repo (no .coach/config.toml in this folder or above it).")
        return 1
    year, day = int(argv[0]), int(argv[1])
    pack = lib.load_pack()
    inputs = lib.ROOT / pack.get("layout", {}).get("inputs_dir", "inputs") / str(year)
    target = inputs / f"day{day:02d}.txt"
    if target.exists():
        print(f"cached: {target.relative_to(lib.ROOT)}")
        return 0
    c = cookie()
    if not c:
        print(
            "No session cookie. Put it in ~/.adventofcode.session (chmod 600) or $ADVENT_OF_CODE_SESSION,\n"
            "or paste your input into " + str(target.relative_to(lib.ROOT))
        )
        return 1
    stamp = lib.COACH / ".last-fetch"
    if stamp.exists() and time.time() - stamp.stat().st_mtime < MIN_INTERVAL:
        print(f"Please wait {MIN_INTERVAL}s between requests.")
        return 1
    ua = lib.load_config().get("fetch", {}).get("user_agent") or DEFAULT_UA
    req = urllib.request.Request(
        f"https://adventofcode.com/{year}/day/{day}/input", headers={"Cookie": f"session={c}", "User-Agent": ua}
    )
    stamp.touch()
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read()
    except urllib.error.HTTPError as e:
        hint = {400: "cookie expired or invalid", 404: "puzzle not unlocked yet"}.get(e.code, "")
        print(f"HTTP {e.code} {hint}".strip())
        return 1
    except urllib.error.URLError as e:
        print(f"network error: {e.reason}")
        return 1
    inputs.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body)
    print(f"saved: {target.relative_to(lib.ROOT)} ({len(body)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
