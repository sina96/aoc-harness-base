# Visualizing from Python

Draw from the **example** input.

```python
def show(lines: list[str], hl: set[tuple[int, int]]) -> None:
    for y, row in enumerate(lines):
        print("".join(f"\x1b[33m{c}\x1b[0m" if (x, y) in hl else c for x, c in enumerate(row)))
```
- Step-by-step: `print("\x1b[H\x1b[2J", end="")` then `time.sleep(0.08)`.
- Graphs: print DOT edges and run `dot -Tsvg`.
