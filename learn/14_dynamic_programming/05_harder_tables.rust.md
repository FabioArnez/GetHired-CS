## In Rust

The deletions of the trace. The words come as `&str` and are read as bytes, because a `&str` cannot be indexed.

```rust run like=trace1
fn fewest_deletions(a: &str, b: &str) -> usize {
    let (a, b) = (a.as_bytes(), b.as_bytes());
    let (n, m) = (a.len(), b.len());
    let mut dp = vec![vec![0; m + 1]; n + 1];
    for i in 0..=n {
        dp[i][0] = i; // base case: nothing of b, so i letters of a go
    }
    for j in 0..=m {
        dp[0][j] = j; // base case: nothing of a, so j letters of b go
    }
    for i in 1..=n {
        for j in 1..=m {
            dp[i][j] = if a[i - 1] == b[j - 1] {
                dp[i - 1][j - 1] // keep both letters
            } else {
                1 + dp[i - 1][j].min(dp[i][j - 1]) // delete one of them
            };
        }
    }
    dp[n][m] // the answer: both whole words
}

fn main() {
    println!("{}", fewest_deletions("tea", "seat"));
}
```

For a table over the stretches of one word, going through the rows from the bottom up is shorter than counting lengths:

```rust part
for i in (0..n).rev() { // dp[i + 1][..] is finished: those stretches begin later
    for j in i + 1..n { // dp[i][j - 1] is finished: that stretch ends earlier
        ...
    }
}
```

Three things to know:

- When you walk back through the table, i and j are `usize`. Test `i > 0` before you read `dp[i - 1][j]`: at the edge of
  the table, `i - 1` panics.
- Collect the letters of the walk in a `Vec<char>` or a `String` and turn them round once at the end:
  `out.chars().rev().collect::<String>()`.
- `j - 1` in the inside of a stretch is a trap for short stretches. With i = 0 and j = 0 it panics, so fill the
  stretches of one letter first, and begin the inner loop at `i + 1`.
