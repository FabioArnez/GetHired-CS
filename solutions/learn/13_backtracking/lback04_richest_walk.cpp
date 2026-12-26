// lback04 · The Richest Walk
//
// `grid` is const: you cannot change it, so there is nothing to put back at the end.
#include "gym.hpp"

int best_walk(const vector<vector<int>>& grid) {
    // >>> SOLUTION
    int rows = ssize(grid), cols = ssize(grid[0]);
    vector<vector<bool>> on_path(rows, vector<bool>(cols));  // the cells of the walk so far

    // The most points of a walk that stands on (r, c) and goes on from there.
    function<int(int, int)> walk = [&](int r, int c) {
        on_path[r][c] = true;  // mark
        int best_after = 0;    // stopping here is always allowed
        for (auto [dr, dc] : {pair{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
            int nr = r + dr, nc = c + dc;
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;
            if (grid[nr][nc] == 0 || on_path[nr][nc]) continue;
            best_after = max(best_after, walk(nr, nc));  // explore
        }
        on_path[r][c] = false;  // unmark: another walk may come through this cell
        return grid[r][c] + best_after;
    };

    int best = 0;
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c)
            if (grid[r][c] != 0) best = max(best, walk(r, c));
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: exponential in the number of cells, about 3^(cells) at worst. O(rows * cols) space.
// * Without a table of marks: take the grid by value, write 0 into a cell while it is on the path, and write its
//   number back afterwards. The copy belongs to the function, and a 0 already means "do not enter".
// * With 16 cells, the marks also fit into the bits of one int. Passed by value, such a mask needs no unmarking.
// * function<int(int, int)> is an indirect call. In a search with many thousand small calls a plain recursive
//   function with the grid and the marks as parameters is faster.
// <<< HIDE
