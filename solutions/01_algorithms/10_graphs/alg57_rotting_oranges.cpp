// alg57 · Rotting Oranges
//
// `grid` is passed by value: it is your own copy, and you may change it.
#include "gym.hpp"

int oranges_rotting(vector<vector<int>> grid) {
    // >>> SOLUTION
    int rows = grid.size(), cols = grid[0].size();
    queue<pair<int, int>> rotten;
    int fresh = 0;
    for (int r = 0; r < rows; ++r) {
        for (int c = 0; c < cols; ++c) {
            if (grid[r][c] == 2) rotten.emplace(r, c);  // every rotten orange is a source at minute 0
            if (grid[r][c] == 1) ++fresh;
        }
    }
    int minutes = 0;
    while (fresh > 0 && !rotten.empty()) {  // stop when nothing is left to rot: no extra, empty minute
        ++minutes;
        for (int left = rotten.size(); left > 0; --left) {  // the oranges that rotted in the previous minute
            auto [r, c] = rotten.front();
            rotten.pop();
            for (auto [nr, nc] : {pair{r + 1, c}, pair{r - 1, c}, pair{r, c + 1}, pair{r, c - 1}}) {
                if (nr < 0 || nr >= rows || nc < 0 || nc >= cols || grid[nr][nc] != 1) continue;
                grid[nr][nc] = 2;  // rot it now, so it is never queued twice
                --fresh;
                rotten.emplace(nr, nc);
            }
        }
    }
    return fresh == 0 ? minutes : -1;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(R * C) time and space.
// * Read the size of the level once, before the loop: rotten.size() grows while you push, so a condition such as
//   i < rotten.size() would mix two minutes.
// * By value or by reference? By value the caller's grid is safe and the copy is visible in the signature. With
//   vector<vector<int>>& the function changes the caller's data: say so before you do it.
// * Without a queue: two vectors, the current and the next frontier, and swap(current, next) after every minute. It
//   makes the levels explicit, and both vectors keep their memory.
// * queue uses a deque inside: push and pop are O(1), and the elements stay in place when it grows.
// <<< HIDE
