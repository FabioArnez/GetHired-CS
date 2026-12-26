// ldp07 · The Easiest Way Down a Slope
#include "gym.hpp"

int easiest_way_down(const vector<vector<int>>& slope) {
    int rows = ssize(slope), cols = ssize(slope[0]);
    // 1. What does a cell mean? dp[r][c] is the smallest effort of a way from the top row down to cell (r, c).
    vector<vector<int>> dp(rows, vector<int>(cols));
    // 3. Where does it start? A way may start on any cell of the top row.
    for (int c = 0; c < cols; ++c) dp[0][c] = slope[0][c];
    // 4. In which order is it filled? Row by row, so that the row above is finished.
    for (int r = 1; r < rows; ++r) {
        for (int c = 0; c < cols; ++c) {
            // 2. Which earlier cells does it need? The cell above, and the cells above-left and above-right
            //    when their column is inside the grid. Add slope[r][c] to the smallest of them.
            // >>> SOLUTION
            int before = dp[r - 1][c];
            if (c > 0) before = min(before, dp[r - 1][c - 1]);
            if (c + 1 < cols) before = min(before, dp[r - 1][c + 1]);
            dp[r][c] = before + slope[r][c];
            // <<< SOLUTION
        }
    }
    // 5. Where is the answer? A way may stop on any cell of the bottom row.
    // >>> SOLUTION
    return ranges::min(dp[rows - 1]);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(rows * cols) time and space. Two rows would do.
// * dp[r - 1][-1] is not the last cell of the row, as in Python. It is memory in front of the row, and reading it
//   raises nothing. Both edges need their test here, the left one and the right one.
// * ranges::min takes a whole container and returns the value. min_element returns an iterator, for when you need the
//   place.
// * min({a, b, c}) with curly brackets takes any number of values.
// * With two rows, swap(above, row) after each round exchanges the two vectors without copying a number.
// <<< HIDE
