// lmat01 · Mirror Along the Anti-Diagonal, In Place
//
// Change the matrix you are given; nothing is returned.
#include "gym.hpp"

void mirror_anti_diagonal(vector<vector<int>>& m) {
    int n = m.size();
    for (int r = 0; r < n; ++r) {
        int width;
        // 1. the half: set `width` to the number of cells of row r above the anti-diagonal (r + c < n - 1)
        // >>> SOLUTION
        width = n - 1 - r;
        // <<< SOLUTION
        for (int c = 0; c < width; ++c) {
            int pr, pc;
            // 2. the partner of (r, c): the row `pr` and the column `pc` that the mirror sends it to
            // >>> SOLUTION
            pr = n - 1 - c;
            pc = n - 1 - r;
            // <<< SOLUTION
            // 3. swap the two cells (given)
            swap(m[r][c], m[pr][pc]);
        }
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time, O(1) extra memory, one swap per pair.
// * int n = m.size() makes the arithmetic signed. m.size() - 1 on an empty matrix is a huge number, not -1, and a
//   loop up to it would run far outside.
// * The & in the parameter is what makes this "in place". Without it, the function works on a copy of all the rows.
// * Two loops over all cells swap each pair twice, and the matrix ends as it began. No compiler can tell you that:
//   test with a matrix that is not symmetric.
// * The same result in two library steps: reverse the order of the rows, then transpose and reverse the rows again.
//   One loop is shorter.
// <<< HIDE
