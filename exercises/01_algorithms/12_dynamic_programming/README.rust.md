```rust
pub fn min_path_sum(grid: &[Vec<i32>]) -> i32 {
    fn best(grid: &[Vec<i32>], r: usize, c: usize) -> i32 {
        if r == 0 && c == 0 {
            return grid[0][0];
        }
        let mut least = i32::MAX;
        if r > 0 {
            least = least.min(best(grid, r - 1, c));  // came from above
        }
        if c > 0 {
            least = least.min(best(grid, r, c - 1));  // came from the left
        }
        grid[r][c] + least
    }
    best(grid, grid.len() - 1, grid[0].len() - 1)
}
```

```rust
pub fn min_path_sum(grid: &[Vec<i32>]) -> i32 {
    fn best(grid: &[Vec<i32>], r: usize, c: usize, memo: &mut [Vec<Option<i32>>]) -> i32 {
        if let Some(known) = memo[r][c] {
            return known;                  // each (r, c) is computed once, then looked up
        }
        let mut least = i32::MAX;
        if r > 0 {
            least = least.min(best(grid, r - 1, c, memo));
        }
        if c > 0 {
            least = least.min(best(grid, r, c - 1, memo));
        }
        let answer = if r == 0 && c == 0 { grid[0][0] } else { grid[r][c] + least };
        memo[r][c] = Some(answer);
        answer
    }
    let mut memo = vec![vec![None; grid[0].len()]; grid.len()];
    best(grid, grid.len() - 1, grid[0].len() - 1, &mut memo)
}
```

```rust
pub fn min_path_sum(grid: &[Vec<i32>]) -> i32 {
    let (rows, cols) = (grid.len(), grid[0].len());
    let mut best = vec![vec![0; cols]; rows];  // vec! clones the row: independent rows
    for r in 0..rows {
        for c in 0..cols {
            best[r][c] = grid[r][c]
                + match (r, c) {
                    (0, 0) => 0,
                    (0, _) => best[r][c - 1],  // first row: only from the left
                    (_, 0) => best[r - 1][c],  // first column: only from above
                    _ => best[r - 1][c].min(best[r][c - 1]),
                };
        }
    }
    best[rows - 1][cols - 1]
}
```

```rust
pub fn min_path_sum(grid: &[Vec<i32>]) -> i32 {
    const INF: i32 = 1_000_000_000;        // not i32::MAX: INF + costs[c] must not overflow
    let mut row = vec![INF; grid[0].len()];  // "row -1" does not exist: infinitely expensive...
    row[0] = 0;                            // ...except the entry that lets best(0, 0) = grid[0][0]
    for costs in grid {
        for c in 0..row.len() {
            let above = row[c];            // still the previous row's value
            let left = if c > 0 { row[c - 1] } else { INF };
            row[c] = costs[c] + above.min(left);
        }
    }
    row[row.len() - 1]
}
```

```rust
pub fn sums_once(items: &[usize], target: usize) -> Vec<bool> {
    let mut reach = vec![false; target + 1];
    reach[0] = true;
    for &x in items {
        for s in (x..=target).rev() {      // DOWNWARD: reach[s - x] is still the old value -> each item once (alg75)
            reach[s] |= reach[s - x];
        }
    }
    reach
}


pub fn sums_with_reuse(items: &[usize], target: usize) -> Vec<bool> {
    let mut reach = vec![false; target + 1];
    reach[0] = true;
    for &x in items {
        for s in x..=target {              // UPWARD: reach[s - x] may already include x -> unlimited reuse (alg69)
            reach[s] |= reach[s - x];
        }
    }
    reach
}
```

```rust
pub fn count_multisets(coins: &[usize], amount: usize) -> u64 {
    let mut ways = vec![0; amount + 1];
    ways[0] = 1;
    for &c in coins {                      // coins OUTSIDE: each multiset counted once -> 2
        for a in c..=amount {
            ways[a] += ways[a - c];
        }
    }
    ways[amount]
}


pub fn count_orders(coins: &[usize], amount: usize) -> u64 {
    let mut ways = vec![0; amount + 1];
    ways[0] = 1;
    for a in 1..=amount {                  // amounts OUTSIDE: every order counted -> 3 (like alg67)
        for &c in coins.iter().filter(|&&c| c <= a) {
            ways[a] += ways[a - c];
        }
    }
    ways[amount]
}
```

```rust part
pub fn solve(data: &Data) -> i32 {
    fn f(data: &Data, i: usize, j: usize, memo: &mut [Vec<Option<i32>>]) -> i32 {  // the state is i and j
        if BASE_CASE {
            return BASE_VALUE;
        }
        if let Some(known) = memo[i][j] {
            return known;
        }
        let answer = COMBINE(f(data, SMALLER_1, memo), f(data, SMALLER_2, memo));  // min / max / sum / any
        memo[i][j] = Some(answer);
        answer
    }
    f(data, START_I, START_J, &mut vec![vec![None; M]; N])  // states that are not small numbers: a HashMap
}
```

```rust part
let (n, m) = (a.len(), b.len());
let mut dp = vec![vec![0; m + 1]; n + 1];
for i in 0..=n { dp[i][0] = BASE_ROW(i); }
for j in 0..=m { dp[0][j] = BASE_COL(j); }
for i in 1..=n {
    for j in 1..=m {
        // the current elements are a[i - 1] and b[j - 1]: the table is shifted by one
        dp[i][j] = TRANSITION(dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1]);
    }
}
dp[n][m]
```

```rust part
let mut prev: Vec<i32> = (0..=m).map(BASE_ROW_0).collect();
let mut cur = vec![0; m + 1];
for i in 1..=n {
    cur[0] = BASE_COL(i);
    for j in 1..=m {
        cur[j] = TRANSITION(prev[j - 1], prev[j], cur[j - 1]);
    }
    std::mem::swap(&mut prev, &mut cur);   // O(1), no new memory; cur is overwritten in the next round
}
prev[m]
```
