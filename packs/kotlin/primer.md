# Thinking in Kotlin for AoC

The coach condenses this to 5–8 lines for the learner's level.

- **Collections do the heavy lifting.** `lines()`, `map`, `filter`, `sumOf`, `groupingBy { }.eachCount()`, `windowed`, `zipWithNext`. Many parts are a pipeline of these.
- **Default to `Long`.** AoC answers often pass 2³¹, and `Int` overflows silently.
- **Data classes are your points and states**: `data class P(val x: Int, val y: Int)` gets `equals`/`hashCode`, so it works as a map key or set member.
- **Read-only vs mutable.** `List`/`Map` are read-only views. Use `MutableList`/`buildList` when you mutate, and copy states in searches.
- **The JDK is there too**: `ArrayDeque` for BFS, `java.util.PriorityQueue(compareBy { it.cost })` for Dijkstra.
- **Expressions everywhere**: `when`, `if` and `try` return values, so you write fewer temporary variables.
- **JDK**: 25 is recommended and any 17+ works. The build uses the JDK you run Gradle with (`JAVA_HOME`, SDKMAN or jenv); `aoc.jdk=25` in `gradle.properties` pins one per repo.
- **Run and test**: `./gradlew -q run -Pmain=y2026.Day07Kt`, `./gradlew test --tests 'y2026.Day07Test'`.
