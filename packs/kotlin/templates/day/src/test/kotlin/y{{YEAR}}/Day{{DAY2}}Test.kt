package y{{YEAR}}

import org.junit.jupiter.api.Assumptions.assumeTrue
import readExample
import kotlin.test.Test
import kotlin.test.assertEquals

class Day{{DAY2}}Test {
    // Expected answers for the examples come from the puzzle text; 0 means "not filled in yet" (test skipped).
    private val example1Want = 0L
    private val example2Want = 0L

    @Test
    fun part1Example() {
        val input = readExample({{YEAR}}, {{DAY}}, 1)
        assumeTrue(input != null && example1Want != 0L, "add inputs/{{YEAR}}/day{{DAY2}}.example.txt and example1Want")
        assertEquals(example1Want, Day{{DAY2}}.part1(input!!))
    }

    @Test
    fun part2Example() {
        val input = readExample({{YEAR}}, {{DAY}}, 2)
        assumeTrue(input != null && example2Want != 0L, "add the example and example2Want")
        assertEquals(example2Want, Day{{DAY2}}.part2(input!!))
    }
}
