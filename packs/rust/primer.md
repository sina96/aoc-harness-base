# Thinking in Rust for AoC

The coach condenses this to 5–8 lines for the learner's level.

- **Parse with iterators.** `input.lines()`, `split_once`, `split_whitespace`, `.parse::<i64>().unwrap()`. `collect()` into whatever type you annotate.
- **Default to `i64`/`u64`.** Overflow panics in debug builds and wraps in release, so pick wide types early.
- **Grids are `Vec<Vec<u8>>`** (`line.bytes().collect()`) or a flat `Vec<u8>` with a width. Bytes are simpler than `char`s here.
- **Indices beat references.** When the borrow checker objects to holding two parts of a grid at once, compute first, then mutate, or work with `(x, y)` indices.
- **Derive what you need.** `#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug)]` makes a point usable in `HashSet`/`HashMap`.
- **The std collections cover AoC**: `HashMap` (entry API), `HashSet`, `VecDeque` (BFS), `BinaryHeap` with `Reverse` (Dijkstra).
- **Version**: the latest stable Rust is recommended (`rustup update stable`); anything from 1.85 works for edition 2024.
- **Run and test**: `cargo run --release --bin y2026d07`, `cargo test --bin y2026d07`.
