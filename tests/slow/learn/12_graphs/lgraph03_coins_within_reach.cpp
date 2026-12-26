// lgraph03 · Coins Within Reach
#include "gym.hpp"

int coins_in_reach(const vector<string>& grid, int r, int c) {
    int rows = ssize(grid), cols = ssize(grid[0]);
    vector<int> seen = {r * cols + c};  // a list of the marked cells, searched from the front at every step
    vector<int> stack = {r * cols + c};
    int coins = 0;
    while (!stack.empty()) {
        int row = stack.back() / cols, col = stack.back() % cols;
        stack.pop_back();
        if (grid[row][col] == '$') ++coins;
        for (auto [dr, dc] : {pair{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
            int nr = row + dr, nc = col + dc;
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols || grid[nr][nc] == '#') continue;
            if (ranges::find(seen, nr * cols + nc) == seen.end()) {
                seen.push_back(nr * cols + nc);
                stack.push_back(nr * cols + nc);
            }
        }
    }
    return coins;
}
