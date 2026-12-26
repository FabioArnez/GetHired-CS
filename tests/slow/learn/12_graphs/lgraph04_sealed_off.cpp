// lgraph04 · Sealed Off From the Edge
#include "gym.hpp"

int sealed_cells(const vector<string>& grid) {
    int rows = ssize(grid), cols = ssize(grid[0]);
    vector<vector<int>> mark(rows, vector<int>(cols));  // the number of the last fill that met the cell
    int fill = 0;
    auto gets_out = [&](int r, int c) {  // a fill of its own for every open cell
        ++fill;
        mark[r][c] = fill;
        vector<pair<int, int>> stack = {{r, c}};
        while (!stack.empty()) {
            auto [row, col] = stack.back();
            stack.pop_back();
            for (auto [dr, dc] : {pair{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                int nr = row + dr, nc = col + dc;
                if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) return true;
                if (grid[nr][nc] == '.' && mark[nr][nc] != fill) {
                    mark[nr][nc] = fill;
                    stack.emplace_back(nr, nc);
                }
            }
        }
        return false;
    };
    int sealed = 0;
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c)
            if (grid[r][c] == '.' && !gets_out(r, c)) ++sealed;
    return sealed;
}
