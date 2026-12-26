// alg79 · Rotate an Image In Place
//
// Change the matrix you are given; nothing is returned.
#include "gym.hpp"

void rotate(vector<vector<int>>& matrix) {
    // >>> SOLUTION
    int n = matrix.size();
    // Step 1: transpose in place. Only the upper triangle (j > i): each pair is swapped once.
    for (int i = 0; i < n; ++i)
        for (int j = i + 1; j < n; ++j) swap(matrix[i][j], matrix[j][i]);
    // Step 2: mirror each row. Transpose then mirror = 90 degrees clockwise.
    for (auto& row : matrix) reverse(row.begin(), row.end());
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time, O(1) extra memory.
// * `for (auto row : matrix)` without the & reverses a copy of each row, and the matrix stays as it was.
// * The parameter is a non-const reference, so the caller sees the change. By value, the work would be lost.
// * The standard library has its own std::rotate (it turns a range). With `using namespace std`, the two names are
//   told apart by their arguments.
// <<< HIDE
