# Rust idioms for AoC

## Parsing
```rust
let nums: Vec<i64> = input.lines().map(|l| l.parse().unwrap()).collect();
let (a, b) = line.split_once(" -> ").unwrap();
let blocks: Vec<&str> = input.split("\n\n").collect();
let grid: Vec<Vec<u8>> = input.lines().map(|l| l.bytes().collect()).collect();
```

## Points and neighbours
```rust
#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug)]
struct P { x: i64, y: i64 }
const DIRS: [(i64, i64); 4] = [(0, -1), (1, 0), (0, 1), (-1, 0)];
// grid lookup that returns None outside the grid:
fn at(g: &[Vec<u8>], x: i64, y: i64) -> Option<u8> {
    g.get(usize::try_from(y).ok()?)?.get(usize::try_from(x).ok()?).copied()
}
```

## Collections
- Counter: `*counts.entry(k).or_insert(0) += 1;`
- Group: `map.entry(k).or_default().push(v);`
- BFS: `let mut q = VecDeque::from([start]); while let Some(p) = q.pop_front() { … }`
- Dijkstra: `BinaryHeap::new()` with `heap.push(Reverse((cost, node)))`, since it's a max-heap.
- Iterators: `windows(2)`, `chunks(3)`, `zip`, `enumerate`, `filter_map`, `fold`, `rev`, `sum::<i64>()`.
- `let … else` for early exits: `let Some((a, b)) = line.split_once(',') else { continue };`.

## Memoization
Pass `&mut HashMap<Key, u64>` into the recursive function, and check and insert around the recursion.

## Tests
Unit tests in `src/bin/tests/yYYYYdDD.rs` (included via `#[path]`) can see the day's private functions. `cargo test --bin yYYYYdDD`.
