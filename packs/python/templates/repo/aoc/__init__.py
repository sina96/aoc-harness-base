"""Shared helpers for reading puzzle inputs.

Inputs live in inputs/<year>/dayDD.txt and are gitignored (AoC asks people not to share them).
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _path(year: int, day: int, suffix: str = "") -> Path:
    return ROOT / "inputs" / str(year) / f"day{day:02d}{suffix}.txt"


def try_input(year: int, day: int) -> str | None:
    p = _path(year, day)
    return p.read_text().rstrip("\n") if p.exists() else None


def read_input(year: int, day: int) -> str:
    s = try_input(year, day)
    if s is None:
        sys.exit(f"missing input: paste it into {_path(year, day)}")
    return s


def read_example(year: int, day: int, n: int = 1) -> str | None:
    """Example n: 1 → dayDD.example.txt, 2 → dayDD.example2.txt (falls back to the first)."""
    for suffix in ([f".example{n}"] if n > 1 else []) + [".example"]:
        p = _path(year, day, suffix)
        if p.exists():
            return p.read_text().rstrip("\n")
    return None
