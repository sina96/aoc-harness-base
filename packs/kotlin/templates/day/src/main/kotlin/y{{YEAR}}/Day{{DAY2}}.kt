// Day {{DAY}}, {{YEAR}}: https://adventofcode.com/{{YEAR}}/day/{{DAY}}
package y{{YEAR}}

import readInput

object Day{{DAY2}} {
    fun part1(input: String): Long = 0

    fun part2(input: String): Long = 0
}

fun main() {
    val input = readInput({{YEAR}}, {{DAY}})
    println("part 1: ${Day{{DAY2}}.part1(input)}")
    println("part 2: ${Day{{DAY2}}.part2(input)}")
}
