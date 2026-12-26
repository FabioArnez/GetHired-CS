// alg92 · Set Matrix Zeroes
#include "gym.hpp"

void set_zeroes(vector<vector<int>>& matrix) {
    const vector<vector<int>> original = matrix;
    int rows = matrix.size(), cols = matrix[0].size();
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c) {
            bool zero = false;
            for (int k = 0; k < cols && !zero; ++k) zero = original[r][k] == 0;
            for (int k = 0; k < rows && !zero; ++k) zero = original[k][c] == 0;
            if (zero) matrix[r][c] = 0;
        }
}
