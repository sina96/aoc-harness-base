# Go footguns in AoC

- **Map iteration order is random.** Sort the keys whenever output or tie-breaking depends on order.
- **`append` aliasing.** Two slices can share a backing array. Copy with `slices.Clone` before branching states in a search.
- **Trailing newline.** `strings.Split` on input ending in `\n` gives an empty last element. The pack's `ReadInput` trims it. Pasted examples may still have one.
- **`%` keeps the sign.** `-7 % 3 == -1`. Use `((a % m) + m) % m` for wrap-around grids.
- **Silent overflow.** `int` is 64-bit and wraps without panicking. Products of large numbers can still exceed it.
- **Struct copies are shallow.** A struct holding a slice shares that slice.
- **Unused variables and imports are errors.** Use `_ = x` while scaffolding.
- **`bufio.Scanner` has a 64 KiB line limit.** Use `os.ReadFile` + `strings.Split` (the pack's default) or `scanner.Buffer`.
