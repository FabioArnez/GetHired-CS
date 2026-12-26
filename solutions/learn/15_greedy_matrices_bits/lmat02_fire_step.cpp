// lmat02 · One Step of the Fire
//
// A cell is a `char`: 'T', 'F' or '.'.
#include "gym.hpp"

vector<vector<char>> fire_step(const vector<vector<char>>& forest) {
    // >>> SOLUTION
    int rows = forest.size();
    int cols = rows ? forest[0].size() : 0;
    auto next = forest;  // written to; `forest` is only read, so its values stay old
    const vector<pair<int, int>> steps = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};
    for (int r = 0; r < rows; ++r) {
        for (int c = 0; c < cols; ++c) {
            if (forest[r][c] != 'F') continue;
            for (auto [dr, dc] : steps) {
                int nr = r + dr, nc = c + dc;
                if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;  // outside the grid
                if (forest[nr][nc] == 'T') next[nr][nc] = 'F';
            }
        }
    }
    return next;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(rows * cols) time, and the same space for the new grid.
// * auto next = forest copies every row. auto& next = forest would be a second name for the same grid, and const
//   stops you from writing into it.
// * forest[-1] is no error in C++ and does not mean "the last row": it reads memory outside the vector. The test
//   against the edges comes before the index.
// * nr and nc are int. With size_t, a step up from row 0 gives a huge number, and nr >= rows alone would catch both
//   edges. That works, but it surprises the reader.
// * The step also works in place: write 'f' for a tree that has just caught fire, count only 'F' as burning, and turn
//   every 'f' into 'F' at the end.
// <<< HIDE
