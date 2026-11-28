# Visualizing from Rust

Draw from the **example** input.

```rust
fn show(grid: &[Vec<u8>], hl: &std::collections::HashSet<(usize, usize)>) {
    for (y, row) in grid.iter().enumerate() {
        let line: String = row.iter().enumerate()
            .map(|(x, &c)| if hl.contains(&(x, y)) { format!("\x1b[33m{}\x1b[0m", c as char) } else { (c as char).to_string() })
            .collect();
        println!("{line}");
    }
}
```
- Step-by-step: `print!("\x1b[H\x1b[2J")` then `std::thread::sleep(Duration::from_millis(80))`.
- Graphs: write DOT lines (`println!("\"{a}\" -> \"{b}\"")`) and run `dot -Tsvg`.
- TUI stretch: ratatui.
