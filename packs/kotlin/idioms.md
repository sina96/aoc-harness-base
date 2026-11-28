# Kotlin idioms for AoC

## Parsing
```kotlin
input.lines().map { it.toInt() }
input.split("\n\n").map { block -> block.lines() }
val (a, b) = line.split(" -> ")                      // destructuring
val nums = Regex("-?\\d+").findAll(line).map { it.value.toLong() }.toList()
val (name, x, y) = Regex("""(\w+) at (\d+),(\d+)""").find(line)!!.destructured
line.trim().split(Regex("\\s+"))
```

## Grids and points
```kotlin
data class P(val x: Int, val y: Int) { operator fun plus(o: P) = P(x + o.x, y + o.y) }
val dirs = listOf(P(0, -1), P(1, 0), P(0, 1), P(-1, 0))
val grid = input.lines()
operator fun List<String>.get(p: P) = getOrNull(p.y)?.getOrNull(p.x)  // null when out of bounds
```

## Collections
- Counter: `xs.groupingBy { it }.eachCount()`; `map.getOrPut(k) { 0 }`; `map.merge(k, 1, Int::plus)`.
- Pairs of neighbours: `zipWithNext()`; sliding windows: `windowed(3)`; batches: `chunked(3)`.
- `partition`, `associateWith`, `flatMap`, `fold`, `scan`, `maxBy`, `sortedWith(compareBy({ it.a }, { it.b }))`.
- Lazy or infinite simulation: `generateSequence(start) { next(it) }.take(100)`.
- BFS: `val q = ArrayDeque(listOf(start)); while (q.isNotEmpty()) { val p = q.removeFirst(); … }`.

## Memoization
`val memo = HashMap<Key, Long>()` then `fun f(k: Key): Long = memo[k] ?: compute(k).also { memo[k] = it }`. Use `getOrPut` only when the computation doesn't recurse into the same map, to avoid concurrent modification.

## Tests
`kotlin.test` (`assertEquals`) on JUnit 5. Skip unfinished examples with `Assumptions.assumeTrue`.
