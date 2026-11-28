// Day {{DAY}}, {{YEAR}}: https://adventofcode.com/{{YEAR}}/day/{{DAY}}
package main

import (
	"fmt"

	"{{MODULE}}/aoc"
)

func part1(input string) int {
	_ = input
	return 0
}

func part2(input string) int {
	_ = input
	return 0
}

func main() {
	input := aoc.ReadInput({{YEAR}}, {{DAY}})
	fmt.Println("part 1:", part1(input))
	fmt.Println("part 2:", part2(input))
}
