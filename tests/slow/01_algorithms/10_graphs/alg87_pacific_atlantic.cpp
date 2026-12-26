// alg87 · Pacific Atlantic Water Flow
#include "gym.hpp"

vector<vector<int>> pacific_atlantic(const vector<vector<int>>& heights) {
    int rows = heights.size(), cols = heights[0].size();
    vector<vector<int>> both, seen(rows, vector<int>(cols, -1));
    for (int r0 = 0; r0 < rows; ++r0) {
        for (int c0 = 0; c0 < cols; ++c0) {
            bool pacific = false, atlantic = false;
            vector<pair<int, int>> todo{{r0, c0}};
            seen[r0][c0] = r0 * cols + c0;
            while (!todo.empty() && !(pacific && atlantic)) {
                auto [r, c] = todo.back();
                todo.pop_back();
                pacific |= r == 0 || c == 0;
                atlantic |= r == rows - 1 || c == cols - 1;
                for (auto [nr, nc] : {pair{r + 1, c}, pair{r - 1, c}, pair{r, c + 1}, pair{r, c - 1}}) {
                    if (nr < 0 || nr >= rows || nc < 0 || nc >= cols || seen[nr][nc] == r0 * cols + c0) continue;
                    if (heights[nr][nc] > heights[r][c]) continue;
                    seen[nr][nc] = r0 * cols + c0;
                    todo.emplace_back(nr, nc);
                }
            }
            if (pacific && atlantic) both.push_back({r0, c0});
        }
    }
    return both;
}
