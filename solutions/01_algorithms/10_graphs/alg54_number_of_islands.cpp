// alg54 · Number of Islands
//
// The cells are `char`: compare with `'1'`. C++ has no recursion limit, but the stack has a fixed size (often 8 MB),
// and a program that uses more crashes. So the advice against deep recursion holds here too.
#include "gym.hpp"

int num_islands(const vector<vector<char>>& grid) {
    // >>> SOLUTION
    if (grid.empty()) return 0;
    int rows = grid.size(), cols = grid[0].size();
    vector<vector<bool>> seen(rows, vector<bool>(cols));
    int islands = 0;
    for (int row = 0; row < rows; ++row) {
        for (int col = 0; col < cols; ++col) {
            if (grid[row][col] != '1' || seen[row][col]) continue;
            ++islands;  // unclaimed land: a new island. Now claim all of it.
            seen[row][col] = true;
            vector<pair<int, int>> todo{{row, col}};
            while (!todo.empty()) {
                auto [r, c] = todo.back();
                todo.pop_back();
                for (auto [nr, nc] : {pair{r + 1, c}, pair{r - 1, c}, pair{r, c + 1}, pair{r, c - 1}}) {
                    if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;
                    if (grid[nr][nc] != '1' || seen[nr][nc]) continue;
                    seen[nr][nc] = true;  // mark on push: each cell enters the stack at most once
                    todo.emplace_back(nr, nc);
                }
            }
        }
    }
    return islands;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(R * C) time and extra space.
// * auto [r, c] = todo.back() copies the pair, and it has to: a reference (auto&) would dangle after pop_back.
// * Check the bounds before you read a cell. Outside a vector, operator[] is undefined behaviour, not an exception;
//   at() would throw.
// * grid[0].size() needs a grid with at least one row: that is why the empty grid comes first.
// * Signed int for rows and columns: with size_t, r - 1 for r = 0 becomes a huge number, and nr < 0 is never true.
// * vector<bool> stores one bit per cell. It is compact, but its elements are not real bool objects: auto& does not
//   bind to one. A flat vector<char> with index r * cols + c is the usual faster choice.
// <<< HIDE
