# Visualizing from Kotlin

Draw from the **example** input.

```kotlin
fun show(grid: List<String>, hl: Set<P>) = grid.forEachIndexed { y, row ->
    println(row.mapIndexed { x, c -> if (P(x, y) in hl) "\u001b[33m$c\u001b[0m" else "$c" }.joinToString(""))
}
```
- Step-by-step: `print("\u001b[H\u001b[2J")` then `Thread.sleep(80)` per frame. Run the jar in a real terminal: Gradle's console mangles ANSI escapes.
- Graphs: `println("\"$a\" -> \"$b\"")` into a `.dot` file and run `dot -Tsvg`.
- A TUI (Mosaic) is experimental. Plain ANSI is the pragmatic choice.
