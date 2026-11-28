//! Shared helpers for reading puzzle inputs.
//! Inputs live in inputs/<year>/dayDD.txt and are gitignored (AoC asks people not to share them).
use std::path::PathBuf;

fn path(year: u32, day: u32, suffix: &str) -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("inputs")
        .join(year.to_string())
        .join(format!("day{day:02}{suffix}.txt"))
}

/// The puzzle input without its trailing newline, if it exists.
pub fn try_input(year: u32, day: u32) -> Option<String> {
    std::fs::read_to_string(path(year, day, "")).ok().map(|s| s.trim_end_matches('\n').to_string())
}

/// The puzzle input, or exit with a hint about where to put it.
pub fn read_input(year: u32, day: u32) -> String {
    try_input(year, day).unwrap_or_else(|| {
        eprintln!("missing input: paste it into {}", path(year, day, "").display());
        std::process::exit(1)
    })
}

/// Example `n`: 1 → dayDD.example.txt, 2 → dayDD.example2.txt (falls back to the first).
pub fn read_example(year: u32, day: u32, n: u32) -> Option<String> {
    let numbered = format!(".example{n}");
    let suffixes: Vec<&str> = if n > 1 { vec![&numbered, ".example"] } else { vec![".example"] };
    suffixes
        .iter()
        .find_map(|s| std::fs::read_to_string(path(year, day, s)).ok())
        .map(|s| s.trim_end_matches('\n').to_string())
}
