// alg57 · Rotting Oranges
#include "gym.hpp"

int oranges_rotting(vector<vector<int>> grid) {
    int rows = grid.size(), cols = grid[0].size();
    auto rotten = [&](int r, int c) { return r >= 0 && r < rows && c >= 0 && c < cols && grid[r][c] == 2; };
    for (int minutes = 0;; ++minutes) {
        vector<pair<int, int>> next;
        bool fresh = false;
        for (int r = 0; r < rows; ++r) {
            for (int c = 0; c < cols; ++c) {
                if (grid[r][c] != 1) continue;
                fresh = true;
                if (rotten(r + 1, c) || rotten(r - 1, c) || rotten(r, c + 1) || rotten(r, c - 1))
                    next.emplace_back(r, c);
            }
        }
        if (!fresh) return minutes;
        if (next.empty()) return -1;
        for (auto [r, c] : next) grid[r][c] = 2;
    }
}
