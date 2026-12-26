// lgraph04 · Sealed Off From the Edge
#include "gym.hpp"

int sealed_cells(const vector<string>& grid) {
    // >>> SOLUTION
    int rows = ssize(grid), cols = ssize(grid[0]);
    vector<vector<bool>> seen(rows, vector<bool>(cols));
    vector<pair<int, int>> stack;
    int sealed = 0;  // the open cells that no walk has reached yet
    for (int r = 0; r < rows; ++r) {
        for (int c = 0; c < cols; ++c) {
            if (grid[r][c] != '.') continue;
            ++sealed;
            if (r == 0 || r == rows - 1 || c == 0 || c == cols - 1) {  // where the answer is known already
                seen[r][c] = true;
                stack.emplace_back(r, c);
            }
        }
    }
    while (!stack.empty()) {  // one fill, with many start cells
        auto [r, c] = stack.back();
        stack.pop_back();
        --sealed;  // every reached cell is taken off the stack exactly once
        for (auto [dr, dc] : {pair{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
            int nr = r + dr, nc = c + dc;
            if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] == '.' && !seen[nr][nc]) {
                seen[nr][nc] = true;
                stack.emplace_back(nr, nc);
            }
        }
    }
    return sealed;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(rows * cols) time and space, for one fill.
// * A set knows its size, a table of marks does not. So the solution counts while it walks.
// * Without a second table: take the grid by value, `vector<string> grid`, and write '#' into every cell that is
//   reached. The parameter is then a copy, and the caller keeps the plan as it was. Say so in an interview.
// * A recursive fill is short, but one call for every cell of a large hall can use up the stack of about 8 MB.
// <<< HIDE
