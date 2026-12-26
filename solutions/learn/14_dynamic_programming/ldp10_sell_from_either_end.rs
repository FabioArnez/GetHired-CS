// ldp10 · Sell From Either End

pub fn best_sale(prices: &[i32]) -> i32 {
    // >>> SOLUTION
    let n = prices.len();
    if n == 0 {
        return 0;
    }
    // dp[i][j] = the most that the cheeses i..=j can still earn when they are what is left on the shelf
    let mut dp = vec![vec![0; n]; n];
    // Rows from the bottom up, cells from left to right: the cell below and the cell to the left are filled.
    for i in (0..n).rev() {
        dp[i][i] = n as i32 * prices[i]; // the last cheese is sold in week n
        for j in i + 1..n {
            let week = (n - (j - i)) as i32; // n - (j - i + 1) cheeses are gone, so this is the next sale
            let sell_left = week * prices[i] + dp[i + 1][j];
            let sell_right = week * prices[j] + dp[i][j - 1];
            dp[i][j] = sell_left.max(sell_right);
        }
    }
    dp[0][n - 1] // the whole shelf
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time and space.
// * The test for n == 0 is needed: n - 1 panics for an empty shelf.
// * The week is calculated in usize and converted once. n - (j - i) cannot go below 0, because j - i is less than n.
// * This order of filling replaces the loop over the lengths. For i = n - 1 the inner range is empty, so dp[i + 1] is
//   never read outside the table.
// * The total is at most 1000 * (1 + 2 + ... + 400), about 80 million, so an i32 is large enough.
// <<< HIDE
