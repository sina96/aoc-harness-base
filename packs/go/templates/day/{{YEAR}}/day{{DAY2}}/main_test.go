package main

import (
	"testing"

	"{{MODULE}}/aoc"
)

// Expected answers for the examples come from the puzzle text; 0 means "not filled in yet" (test skipped).
var (
	example1Want = 0
	example2Want = 0
)

func TestPart1Example(t *testing.T) {
	in, ok := aoc.ReadExample({{YEAR}}, {{DAY}}, 1)
	if !ok || example1Want == 0 {
		t.Skip("add inputs/{{YEAR}}/day{{DAY2}}.example.txt and set example1Want")
	}
	if got := part1(in); got != example1Want {
		t.Errorf("part1(example) = %d, want %d", got, example1Want)
	}
}

func TestPart2Example(t *testing.T) {
	in, ok := aoc.ReadExample({{YEAR}}, {{DAY}}, 2)
	if !ok || example2Want == 0 {
		t.Skip("add the example and set example2Want")
	}
	if got := part2(in); got != example2Want {
		t.Errorf("part2(example) = %d, want %d", got, example2Want)
	}
}

func BenchmarkParts(b *testing.B) {
	in, ok := aoc.TryInput({{YEAR}}, {{DAY}})
	if !ok {
		b.Skip("no input yet")
	}
	for b.Loop() {
		part1(in)
		part2(in)
	}
}
