## In Rust

The table is a `Vec<i32>`. The five questions are answered in the same places.

```rust run like=trace3
fn cheapest_crossing(heights: &[i32]) -> i32 {
    let n = heights.len();
    let mut dp = vec![0; n]; // 1. dp[i]: cheapest cost from stone 0 to stone i
    if n > 1 {
        dp[1] = (heights[1] - heights[0]).abs(); // 3. it starts with dp[0] = 0 and dp[1]
    }
    // 4. the order: left to right
    for i in 2..n {
        let step = dp[i - 1] + (heights[i] - heights[i - 1]).abs(); // 2. two cells before it
        let leap = dp[i - 2] + (heights[i] - heights[i - 2]).abs();
        dp[i] = step.min(leap);
    }
    dp[n - 1] // 5. the answer: the last cell
}

fn main() {
    println!("{}", cheapest_crossing(&[5, 1, 4, 9, 3, 7, 6]));
}
```

There is no `@cache`. For the recursion with a memory you lend the memory to every call, and `None` says "not known
yet":

```rust
fn cheapest(heights: &[i32], i: usize, memo: &mut Vec<Option<i32>>) -> i32 {
    if i == 0 {
        return 0;
    }
    if let Some(known) = memo[i] {
        return known;
    }
    let mut best = cheapest(heights, i - 1, memo) + (heights[i] - heights[i - 1]).abs();
    if i >= 2 {
        best = best.min(cheapest(heights, i - 2, memo) + (heights[i] - heights[i - 2]).abs());
    }
    memo[i] = Some(best);
    best
}
```

Three things to know:

- `dp[i - 1]` with i = 0 panics, where Python would read the last cell without a word. A wrong guard at the start of the
  table is found at the first run.
- Tables that count ways grow fast. An overflow panics in a debug build and gives a wrong number in a release build.
  Choose `u64` or `i64` before you write the table.
- `vec![0; n]` gets the type of its cells from their use. When the compiler cannot decide, write `vec![0_i64; n]`.
