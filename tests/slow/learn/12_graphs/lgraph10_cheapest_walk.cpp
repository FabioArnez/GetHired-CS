// lgraph10 · Cheapest Walk Across a Grid
#include "gym.hpp"

int cheapest_walk(const vector<vector<int>>& grid) {
    int rows = ssize(grid), cols = ssize(grid[0]);
    vector<int> best(rows * cols, INT_MAX);
    vector<bool> done(rows * cols);
    best[0] = grid[0][0];
    while (!done[rows * cols - 1]) {
        int at = -1;  // no heap: look through all the cells for the cheapest one, every time
        for (int k = 0; k < rows * cols; ++k)
            if (!done[k] && best[k] != INT_MAX && (at == -1 || best[k] < best[at])) at = k;
        done[at] = true;
        int r = at / cols, c = at % cols;
        for (auto [dr, dc] : {pair{-1, 0}, {1, 0}, {0, -1}, {0, 1}}) {
            int nr = r + dr, nc = c + dc;
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;
            best[nr * cols + nc] = min(best[nr * cols + nc], best[at] + grid[nr][nc]);
        }
    }
    return best[rows * cols - 1];
}
