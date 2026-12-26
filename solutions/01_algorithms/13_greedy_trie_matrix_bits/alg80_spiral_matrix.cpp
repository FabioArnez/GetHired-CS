// alg80 · Spiral Matrix
#include "gym.hpp"

vector<int> spiral_order(const vector<vector<int>>& matrix) {
    // >>> SOLUTION
    if (matrix.empty()) return {};
    vector<int> out;
    int top = 0, bottom = ssize(matrix) - 1;  // the rectangle that is still to visit, borders included
    int left = 0, right = ssize(matrix[0]) - 1;
    while (top <= bottom && left <= right) {
        for (int c = left; c <= right; ++c) out.push_back(matrix[top][c]);
        ++top;
        for (int r = top; r <= bottom; ++r) out.push_back(matrix[r][right]);
        --right;
        if (top <= bottom) {  // otherwise the row just taken was the last one
            for (int c = right; c >= left; --c) out.push_back(matrix[bottom][c]);
            --bottom;
        }
        if (left <= right) {  // otherwise the column just taken was the last one
            for (int r = bottom; r >= top; --r) out.push_back(matrix[r][left]);
            ++left;
        }
    }
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(m * n) time, O(1) extra space besides the output.
// * The borders are signed on purpose. With size_t, right becomes huge after --right at column 0, and c >= 0 is
//   always true, so the loop that walks back never ends.
// * matrix[0] on an empty matrix is undefined behaviour, so that check comes first. A matrix of empty rows needs no
//   check of its own: right is -1, and the loop does not start.
// * out.reserve(m * n) is worth a line: the size is known.
// * The whole top row at once: out.insert(out.end(), row.begin() + left, row.begin() + right + 1).
// <<< HIDE
