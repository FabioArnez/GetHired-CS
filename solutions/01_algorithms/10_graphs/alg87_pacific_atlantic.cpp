// alg87 · Pacific Atlantic Water Flow
#include "gym.hpp"

vector<vector<int>> pacific_atlantic(const vector<vector<int>>& heights) {
    // >>> SOLUTION
    int rows = heights.size(), cols = heights[0].size();
    using Cell = pair<int, int>;

    // All cells whose water can reach one of the given cells: a search UPHILL from all of them at once.
    auto reachable = [&](vector<Cell> stack) {
        vector<vector<bool>> seen(rows, vector<bool>(cols));
        for (auto [r, c] : stack) seen[r][c] = true;
        while (!stack.empty()) {
            auto [r, c] = stack.back();
            stack.pop_back();
            for (auto [nr, nc] : {Cell{r + 1, c}, Cell{r - 1, c}, Cell{r, c + 1}, Cell{r, c - 1}}) {
                if (nr < 0 || nr >= rows || nc < 0 || nc >= cols || seen[nr][nc]) continue;
                if (heights[nr][nc] < heights[r][c]) continue;  // water does not flow up from there to (r, c)
                seen[nr][nc] = true;  // mark on push: each cell enters the stack at most once
                stack.emplace_back(nr, nc);
            }
        }
        return seen;
    };

    vector<Cell> top_left, bottom_right;
    for (int r = 0; r < rows; ++r) {
        top_left.emplace_back(r, 0);
        bottom_right.emplace_back(r, cols - 1);
    }
    for (int c = 0; c < cols; ++c) {
        top_left.emplace_back(0, c);
        bottom_right.emplace_back(rows - 1, c);
    }
    auto pacific = reachable(std::move(top_left)), atlantic = reachable(std::move(bottom_right));

    vector<vector<int>> both;
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c)
            if (pacific[r][c] && atlantic[r][c]) both.push_back({r, c});
    return both;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(R * C) time and space.
// * reachable takes its vector by value, because it uses it up as the stack. move hands the vectors over without a
//   copy.
// * The lambda captures by reference ([&]). That is safe here, because it does not outlive the function. A lambda that
//   is stored or returned must capture by value.
// * Returning seen from the lambda does not copy it: the vector is built in place or moved.
// * A recursive DFS goes 40_000 calls deep on a flat grid. At about 100 bytes per call that may still fit, but nothing
//   warns you when it does not.
// * vector<bool> packs the marks into bits; bitset<40'000> would do too, and has & for the intersection.
// <<< HIDE
