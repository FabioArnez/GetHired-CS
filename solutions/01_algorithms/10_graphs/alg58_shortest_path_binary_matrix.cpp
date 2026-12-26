// alg58 · Shortest Path in a Binary Matrix
//
// `grid` is passed by value: it is your own copy, and you may change it.
#include "gym.hpp"

int shortest_path_binary_matrix(vector<vector<int>> grid) {
    // >>> SOLUTION
    int n = grid.size();
    if (grid[0][0] != 0 || grid[n - 1][n - 1] != 0) return -1;
    vector<vector<int>> length(n, vector<int>(n));  // cells on the shortest path to here; 0 = not reached yet
    length[0][0] = 1;
    queue<pair<int, int>> todo;
    todo.emplace(0, 0);
    while (!todo.empty()) {
        auto [r, c] = todo.front();
        todo.pop();
        if (r == n - 1 && c == n - 1) return length[r][c];  // cells leave the queue in order of distance
        // The 8 neighbours, cut off at the border. (r, c) itself is skipped, because it has a length already.
        for (int nr = max(r - 1, 0); nr <= min(r + 1, n - 1); ++nr) {
            for (int nc = max(c - 1, 0); nc <= min(c + 1, n - 1); ++nc) {
                if (grid[nr][nc] != 0 || length[nr][nc] != 0) continue;
                length[nr][nc] = length[r][c] + 1;  // mark when pushing: never queued twice
                todo.emplace(nr, nc);
            }
        }
    }
    return -1;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time and space.
// * Limits with max and min replace four bounds checks, and an index outside the grid never exists.
// * Without the second matrix: write the lengths into grid itself. A reached cell is then not 0 any more, so it looks
//   blocked, which is what you want.
// * A vector<vector<int>> makes one allocation per row. A flat vector<int>(n * n) with index r * n + c is one block,
//   and the queue can hold one int per cell instead of a pair.
// * If the moves had different costs, the queue would become a priority_queue (Dijkstra). With an estimate of
//   the distance to the goal added to the key, it is A*.
// <<< HIDE
