// lgraph10 · Cheapest Walk Across a Grid
#include "gym.hpp"

int cheapest_walk(const vector<vector<int>>& grid) {
    // >>> SOLUTION
    int rows = ssize(grid), cols = ssize(grid[0]);
    vector<vector<int>> best(rows, vector<int>(cols, INT_MAX));  // the best cost known so far for every cell
    best[0][0] = grid[0][0];                                     // the walk stands on the first cell too
    using Entry = tuple<int, int, int>;                          // (known cost, row, column)
    priority_queue<Entry, vector<Entry>, greater<>> heap;        // the smallest cost on top
    heap.emplace(grid[0][0], 0, 0);
    while (!heap.empty()) {
        auto [cost, r, c] = heap.top();
        heap.pop();
        if (cost > best[r][c]) continue;  // a stale entry: a cheaper one for this cell came out earlier
        if (r == rows - 1 && c == cols - 1) return cost;  // the target is settled: its cost is final
        for (auto [dr, dc] : {pair{-1, 0}, {1, 0}, {0, -1}, {0, 1}}) {
            int nr = r + dr, nc = c + dc;
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;
            int next = cost + grid[nr][nc];  // stepping onto a cell costs that cell's number
            if (next < best[nr][nc]) {
                best[nr][nc] = next;
                heap.emplace(next, nr, nc);
            }
        }
    }
    return best[rows - 1][cols - 1];  // never reached: the last cell can always be reached
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(R * C * log(R * C)) time, O(R * C) space.
// * `cost > best[r][c]` finds stale entries without a set of settled cells: an old entry holds a cost that has been
//   improved since.
// * INT_MAX is only compared. The sum `cost + grid[nr][nc]` starts from a real cost, so it cannot overflow: a walk
//   visits at most 40 000 cells of at most 10^6 each, and the cheapest one far fewer.
// * greater<> with nothing between the brackets compares tuples as they are. The default, less, would put the largest
//   cost on top.
// * heap.top() is const, so the entry is copied and not moved out. For three ints that does not matter.
// <<< HIDE
