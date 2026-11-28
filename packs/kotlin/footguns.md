# Kotlin footguns in AoC

- **`Int` overflow is silent.** Use `Long` for answers, and `sumOf { it.toLong() }`.
- **`split(" ")` with repeated spaces** yields empty strings. Use `trim().split(Regex("\\s+"))`.
- **Read-only isn't immutable.** A `List` backed by a `MutableList` can still change, so copy states in BFS/DFS.
- **Arrays don't compare by value.** `IntArray`/`Array` are bad map keys. Use `List` or a data class.
- **`getOrPut` while recursing** into the same `HashMap` can throw `ConcurrentModificationException`.
- **Deep recursion** throws `StackOverflowError`. Use an explicit stack or `tailrec` where it applies.
- **JVM warm-up** makes first-run timings noisy. Don't trust one measurement.
- **`!!`** hides parse bugs as NPEs. Prefer `?: error("bad line: $line")` with context.
