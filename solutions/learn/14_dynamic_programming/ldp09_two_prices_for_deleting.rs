// ldp09 · Two Prices for Deleting

pub fn cheapest_to_equal(a: &str, b: &str, cost_a: i32, cost_b: i32) -> i32 {
    let (a, b) = (a.as_bytes(), b.as_bytes()); // a[i] is a byte now
    let (n, m) = (a.len(), b.len());
    // 1. the cell: dp[i][j] = the lowest price that makes the first i letters of a
    //    and the first j letters of b equal
    let mut dp: Vec<Vec<i32>> = vec![vec![0; m + 1]; n + 1];
    // 3. the base cases: one of the two prefixes is empty
    for i in 1..=n {
        // column 0: the prefix of b is empty
        // >>> SOLUTION
        dp[i][0] = i as i32 * cost_a;
        // <<< SOLUTION
    }
    for j in 1..=m {
        // row 0: the prefix of a is empty
        // >>> SOLUTION
        dp[0][j] = j as i32 * cost_b;
        // <<< SOLUTION
    }
    // 4. the order: row by row, so the cells above and to the left are filled
    for i in 1..=n {
        for j in 1..=m {
            if a[i - 1] == b[j - 1] {
                dp[i][j] = dp[i - 1][j - 1]; // 2. equal last letters: keep both, pay nothing
            } else {
                // 2. different last letters: delete one of them. Each way has its own
                //    neighbouring cell and its own price. Take the cheaper.
                // >>> SOLUTION
                dp[i][j] = (dp[i - 1][j] + cost_a).min(dp[i][j - 1] + cost_b);
                // <<< SOLUTION
            }
        }
    }
    dp[n][m] // 5. the answer: both whole words
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * m) time and space.
// * i is a usize and the price is an i32, so the product needs a conversion: i as i32 * cost_a. `as` binds more
//   tightly than *, so no brackets are needed.
// * dp[i][0] = dp[i - 1][0] + cost_a gives the same column without a conversion.
// * vec![vec![0; m + 1]; n + 1] clones the inner row, so the rows are independent.
// * The new names a and b hide the parameters. That is common in Rust when only the form of a value changes.
// <<< HIDE
