# Rust footguns in AoC

- **Overflow panics in debug, wraps in release.** Use `u64`/`i64` by default. `checked_add` / `wrapping_mul` make intent explicit.
- **`usize` underflow at grid edges.** `x - 1` when `x == 0` panics. Use `checked_sub`, or `i64` coordinates with bounds checks.
- **`as` truncates silently.** Prefer `try_from` when the value might not fit.
- **`%` is remainder, not modulo.** `(-7) % 3 == -1`. Use `rem_euclid` for wrap-around.
- **Borrow-checker fights** usually mean restructuring: index-based access, collect then mutate, or `std::mem::take`. Leave `Rc<RefCell<…>>` aside for puzzles.
- **Deep recursion has no tail-call elimination.** A deep DFS can overflow the stack, so use an explicit `Vec` stack.
- **Timing in debug is meaningless.** Always `--release`.
- **`HashMap` iteration order is arbitrary.** Sort before printing or tie-breaking.
