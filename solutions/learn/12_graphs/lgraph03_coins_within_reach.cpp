// lgraph03 · Coins Within Reach
#include "gym.hpp"

int coins_in_reach(const vector<string>& grid, int r, int c) {
    int rows = ssize(grid), cols = ssize(grid[0]);
    vector<vector<bool>> seen(rows, vector<bool>(cols));  // start: marked, and on the stack
    seen[r][c] = true;
    vector<pair<int, int>> stack = {{r, c}};
    int coins = 0;
    while (!stack.empty()) {
        auto [row, col] = stack.back();  // take a cell
        stack.pop_back();
        // Count the coin, if this cell has one.
        // >>> SOLUTION
        if (grid[row][col] == '$') ++coins;
        // <<< SOLUTION
        for (auto [dr, dc] : {pair{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {  // 1. step in each direction
            int nr = row + dr, nc = col + dc;
            // 2. inside the grid?  3. not rock?  4. new?  Then mark the cell and put it on the stack.
            // >>> SOLUTION
            if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] != '#' && !seen[nr][nc]) {
                seen[nr][nc] = true;
                stack.emplace_back(nr, nc);
            }
            // <<< SOLUTION
        }
    }
    return coins;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(rows * cols) time and space.
// * A cell of the map is a char: compare it with '$' and '#' in single quotes. "$" in double quotes is a string, and
//   the comparison does not compile.
// * The bounds come first: && stops at the first test that is false, so grid[nr][nc] is never read outside the map.
//   In Python row -1 is the last row. Here it is undefined behaviour.
// * `auto [row, col] = stack.back()` copies the pair. With `auto& [row, col]` the names would refer to an element
//   that pop_back removes in the next line.
// * unordered_set<pair<int, int>> does not compile, because the library has no hash for a pair. A table of marks with
//   the shape of the grid needs none, and it is faster.
// <<< HIDE
