## In Rust

The crossing of the trace. A table with rows and columns is a vector of vectors.

```rust run like=trace1
fn cheapest_crossing(field: &[Vec<i32>]) -> i32 {
    let (rows, cols) = (field.len(), field[0].len());
    let mut dp = vec![vec![0; cols]; rows]; // 1. dp[r][c]: the cheapest way to (r, c)
    dp[0][0] = field[0][0]; // 3. the start, the first row and the first column
    for c in 1..cols {
        dp[0][c] = dp[0][c - 1] + field[0][c];
    }
    for r in 1..rows {
        dp[r][0] = dp[r - 1][0] + field[r][0];
    }
    // 4. row by row
    for r in 1..rows {
        for c in 1..cols {
            // 2. from above or from the left
            dp[r][c] = field[r][c] + dp[r - 1][c].min(dp[r][c - 1]);
        }
    }
    dp[rows - 1][cols - 1] // 5. the bottom-right cell
}

fn main() {
    let field = [vec![7, 1, 3, 9], vec![5, 5, 8, 6], vec![8, 1, 3, 4]];
    println!("{}", cheapest_crossing(&field));
}
```

When a cell reads only the row above, two rows are enough. `swap` exchanges two vectors without copying their numbers:

```rust part
let (mut above, mut row) = (vec![0; cols], vec![0; cols]);
for r in 1..rows {
    ...                                  // fill `row` from `above`
    std::mem::swap(&mut above, &mut row); // the finished row is `above` in the next round
}
```

Three things to know:

- After the `swap`, `row` still holds the numbers of two rows ago. Every cell must be written again, also the ones that
  become 0. In the table for two strings that means an `else` for letters that differ.
- For two strings, take `a.as_bytes()` and `b.as_bytes()` first. `a.chars().nth(i)` walks from the front each time and
  makes the table slower by a factor of n.
- `let above = &dp[r - 1];` and then `dp[r][c] = ..` does not compile, because `dp` is borrowed. Index with
  `dp[r - 1][c]` each time, or take the rows apart with `split_at_mut`.
