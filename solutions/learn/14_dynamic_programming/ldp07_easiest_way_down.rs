// ldp07 · The Easiest Way Down a Slope

pub fn easiest_way_down(slope: &[Vec<i32>]) -> i32 {
    let (rows, cols) = (slope.len(), slope[0].len());
    // 1. What does a cell mean? dp[r][c] is the smallest effort of a way from the top row down to cell (r, c).
    let mut dp: Vec<Vec<i32>> = vec![vec![0; cols]; rows];
    // 3. Where does it start? A way may start on any cell of the top row.
    for c in 0..cols {
        dp[0][c] = slope[0][c];
    }
    // 4. In which order is it filled? Row by row, so that the row above is finished.
    for r in 1..rows {
        for c in 0..cols {
            // 2. Which earlier cells does it need? The cell above, and the cells above-left and above-right
            //    when their column is inside the grid. Add slope[r][c] to the smallest of them.
            // >>> SOLUTION
            let mut before = dp[r - 1][c];
            if c > 0 {
                before = before.min(dp[r - 1][c - 1]);
            }
            if c + 1 < cols {
                before = before.min(dp[r - 1][c + 1]);
            }
            dp[r][c] = before + slope[r][c];
            // <<< SOLUTION
        }
    }
    // 5. Where is the answer? A way may stop on any cell of the bottom row.
    // >>> SOLUTION
    dp[rows - 1].iter().copied().min().unwrap() // a row is never empty
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(rows * cols) time and space. Two rows would do.
// * c - 1 with c = 0 panics, because a usize cannot be negative. The bug this exercise is built around, a silent read
//   of the last cell, becomes a loud one.
// * min on an iterator gives an Option, because a list can be empty. min between two numbers is a method: a.min(b).
// * The three cells are neighbours, so a slice works as well: dp[r - 1][c.saturating_sub(1)..cols.min(c +
//   2)].iter().min().
// * dp[r][c] = .. while a reference into dp[r - 1] is alive does not compile. Copy the number out first, as here, or
//   take the rows apart with split_at_mut.
// <<< HIDE
