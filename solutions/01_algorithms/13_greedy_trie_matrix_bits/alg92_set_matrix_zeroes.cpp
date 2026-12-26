// alg92 · Set Matrix Zeroes
//
// Change the matrix you are given; nothing is returned.
#include "gym.hpp"

void set_zeroes(vector<vector<int>>& matrix) {
    // >>> SOLUTION
    int rows = matrix.size(), cols = matrix[0].size();
    // matrix[0][0] can hold only one mark. It marks row 0; this flag stands for column 0.
    bool clear_col0 = ranges::any_of(matrix, [](const auto& row) { return row[0] == 0; });
    // Read: matrix[r][0] marks row r, matrix[0][c] marks column c.
    for (int r = 0; r < rows; ++r)
        for (int c = 1; c < cols; ++c)
            if (matrix[r][c] == 0) matrix[r][0] = matrix[0][c] = 0;
    // Write: the inner cells first, while row 0 and column 0 still hold the marks.
    for (int r = 1; r < rows; ++r)
        for (int c = 1; c < cols; ++c)
            if (matrix[r][0] == 0 || matrix[0][c] == 0) matrix[r][c] = 0;
    if (matrix[0][0] == 0) ranges::fill(matrix[0], 0);  // before column 0, which overwrites the corner
    if (clear_col0)
        for (auto& row : matrix) row[0] = 0;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(R * C) time, O(1) extra space.
// * `auto& row` in the last loop changes the matrix; `auto row` would change a copy and compile without a word.
// * The simple version with O(R + C) memory uses two vector<bool>, one for rows and one for columns. That beats two
//   unordered_set<int>: the keys are small numbers from 0.
// * The memory is row by row, so keep c in the inner loop. Swapping the loops jumps to another row at every step and
//   is much slower for large matrices.
// * A special value as a mark (such as INT_MIN for "will be 0") fails as soon as the input contains it.
// <<< HIDE
