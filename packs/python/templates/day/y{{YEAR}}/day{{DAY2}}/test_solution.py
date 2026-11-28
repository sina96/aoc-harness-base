import pytest

from aoc import read_example
from y{{YEAR}}.day{{DAY2}}.solution import part1, part2

# Expected example answers come from the puzzle text; 0 = not filled in yet (test skipped).
EXAMPLE1_WANT = 0
EXAMPLE2_WANT = 0


def test_part1_example():
    data = read_example({{YEAR}}, {{DAY}}, 1)
    if data is None or EXAMPLE1_WANT == 0:
        pytest.skip("add inputs/{{YEAR}}/day{{DAY2}}.example.txt and EXAMPLE1_WANT")
    assert part1(data) == EXAMPLE1_WANT


def test_part2_example():
    data = read_example({{YEAR}}, {{DAY}}, 2)
    if data is None or EXAMPLE2_WANT == 0:
        pytest.skip("add the example and EXAMPLE2_WANT")
    assert part2(data) == EXAMPLE2_WANT
