"""Day {{DAY}}, {{YEAR}}: https://adventofcode.com/{{YEAR}}/day/{{DAY}}"""

from __future__ import annotations

import sys
import time

from aoc import read_input


def part1(data: str) -> int:
    return 0


def part2(data: str) -> int:
    return 0


if __name__ == "__main__":
    data = read_input({{YEAR}}, {{DAY}})
    for name, fn in (("part 1", part1), ("part 2", part2)):
        t0 = time.perf_counter()
        answer = fn(data)
        timing = f"  ({(time.perf_counter() - t0) * 1000:.1f} ms)" if "--time" in sys.argv else ""
        print(f"{name}: {answer}{timing}")
