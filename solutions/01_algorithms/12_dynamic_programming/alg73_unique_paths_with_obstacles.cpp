// alg73 · Unique Paths with Obstacles
//
// The tests stay below 2^63, so `long long` is enough for the count.
#include "gym.hpp"

long long unique_paths_with_obstacles(const vector<vector<int>>& grid) {
    // >>> SOLUTION
    int cols = grid[0].size();
    vector<long long> ways(cols, 0);  // ways[c]: paths to (current row, c); one row is enough
    ways[0] = 1;                      // as if we entered the first cell from above
    for (const auto& row : grid) {
        for (int c = 0; c < cols; ++c) {
            if (row[c] == 1) ways[c] = 0;             // no path goes through an obstacle
            else if (c > 0) ways[c] += ways[c - 1];  // from above (the old value) + from the left
        }
    }
    return ways.back();
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(rows * cols) time, O(cols) space.
// * Counts of paths grow fast: a 17 x 18 grid without obstacles already has more paths than an int can hold. Ask for
//   the limits, or whether the count is wanted modulo 10^9 + 7.
// * `const auto& row` avoids copying every row.
// <<< HIDE
