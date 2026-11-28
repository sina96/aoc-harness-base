// Package aoc holds the small shared helpers for reading puzzle inputs.
// Inputs live in inputs/<year>/dayDD.txt and are gitignored (AoC asks people not to share them).
package aoc

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

// Root walks up from the working directory to the folder holding go.mod.
func Root() string {
	dir, err := os.Getwd()
	if err != nil {
		panic(err)
	}
	for {
		if _, err := os.Stat(filepath.Join(dir, "go.mod")); err == nil {
			return dir
		}
		parent := filepath.Dir(dir)
		if parent == dir {
			panic("go.mod not found above the working directory")
		}
		dir = parent
	}
}

func path(year, day int, suffix string) string {
	return filepath.Join(Root(), "inputs", fmt.Sprint(year), fmt.Sprintf("day%02d%s.txt", day, suffix))
}

// TryInput returns the puzzle input with the trailing newline trimmed, and whether it exists.
func TryInput(year, day int) (string, bool) {
	b, err := os.ReadFile(path(year, day, ""))
	if err != nil {
		return "", false
	}
	return strings.TrimRight(string(b), "\n"), true
}

// ReadInput returns the puzzle input or exits with a hint about where to put it.
func ReadInput(year, day int) string {
	s, ok := TryInput(year, day)
	if !ok {
		fmt.Fprintf(os.Stderr, "missing input: paste it into %s\n", path(year, day, ""))
		os.Exit(1)
	}
	return s
}

// ReadExample returns example n (1 → dayDD.example.txt, 2 → dayDD.example2.txt, falling back to the first).
func ReadExample(year, day, n int) (string, bool) {
	suffixes := []string{".example"}
	if n > 1 {
		suffixes = []string{fmt.Sprintf(".example%d", n), ".example"}
	}
	for _, s := range suffixes {
		if b, err := os.ReadFile(path(year, day, s)); err == nil {
			return strings.TrimRight(string(b), "\n"), true
		}
	}
	return "", false
}
