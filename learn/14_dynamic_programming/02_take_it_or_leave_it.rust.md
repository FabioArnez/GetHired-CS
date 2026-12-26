## In Rust

The table is a vector of rows. A weight is a `usize` here, because it is subtracted from an index.

```rust run like=trace1
fn best_value(weights: &[usize], values: &[i32], cap: usize) -> i32 {
    let n = weights.len();
    let mut dp = vec![vec![0; cap + 1]; n + 1]; // 1. dp[i][c]; 3. row 0 is all zeros
    // 4. the order: row by row
    for i in 1..=n {
        let (w, v) = (weights[i - 1], values[i - 1]);
        for c in 0..=cap {
            dp[i][c] = dp[i - 1][c]; // 2. leave it ...
            if w <= c {
                dp[i][c] = dp[i][c].max(dp[i - 1][c - w] + v); // ... or take it
            }
        }
    }
    dp[n][cap] // 5. the answer: bottom right
}

fn main() {
    println!("{}", best_value(&[1, 4, 5, 2], &[3, 7, 9, 8], 6));
}
```

With one row, the direction of the inner loop decides how often an item may be used:

```rust part
for c in (w..=cap).rev() { dp[c] = dp[c].max(dp[c - w] + v); } // each item at most once
for c in w..=cap { dp[c] = dp[c].max(dp[c - w] + v); }         // each item any number of times
```

Three things to know:

- `cap..=w` does not count down, it is empty. Counting down is `(w..=cap).rev()`. If w is larger than cap, that range is
  empty as well, so an item that never fits needs no test.
- `c - w` panics when the item does not fit. The test `w <= c` must come first, and with a range that starts at w it is
  not needed at all.
- When the cells count ways and do not hold a best value, an `i32` is soon too small. Use `u64`. Many problems ask for
  the count modulo 1,000,000,007 instead.
