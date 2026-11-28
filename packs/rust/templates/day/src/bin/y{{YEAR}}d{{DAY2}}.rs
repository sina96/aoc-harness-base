//! Day {{DAY}}, {{YEAR}}: https://adventofcode.com/{{YEAR}}/day/{{DAY}}

fn part1(input: &str) -> u64 {
    let _ = input;
    0
}

fn part2(input: &str) -> u64 {
    let _ = input;
    0
}

fn main() {
    let input = {{MODULE}}::read_input({{YEAR}}, {{DAY}});
    println!("part 1: {}", part1(&input));
    println!("part 2: {}", part2(&input));
}

// Tests live in their own file so they stay editable in every coach mode.
#[cfg(test)]
#[path = "tests/y{{YEAR}}d{{DAY2}}.rs"]
mod tests;
