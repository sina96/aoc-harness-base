use super::*;

// Expected answers for the examples come from the puzzle text; 0 means "not filled in yet" (test passes vacuously).
const EXAMPLE1_WANT: u64 = 0;
const EXAMPLE2_WANT: u64 = 0;

#[test]
fn part1_example() {
    let Some(input) = {{MODULE}}::read_example({{YEAR}}, {{DAY}}, 1) else {
        eprintln!("skipped: add inputs/{{YEAR}}/day{{DAY2}}.example.txt");
        return;
    };
    if EXAMPLE1_WANT == 0 {
        eprintln!("skipped: set EXAMPLE1_WANT");
        return;
    }
    assert_eq!(part1(&input), EXAMPLE1_WANT);
}

#[test]
fn part2_example() {
    let Some(input) = {{MODULE}}::read_example({{YEAR}}, {{DAY}}, 2) else {
        eprintln!("skipped: add the example");
        return;
    };
    if EXAMPLE2_WANT == 0 {
        eprintln!("skipped: set EXAMPLE2_WANT");
        return;
    }
    assert_eq!(part2(&input), EXAMPLE2_WANT);
}
