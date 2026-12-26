// lcpp02 · Add a Total to Every Row
#include "gym.hpp"

void add_row_totals(vector<vector<int>>& rows) {
    // >>> SOLUTION
    for (auto& row : rows) {
        int total = 0;
        for (int x : row) total += x;
        row.push_back(total);
    }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(number of cells) time.
// * `for (auto row : rows)` would copy every row, add the total to the copy, and throw it away.
// * The inner loop may use a plain `int x`: it only reads.
// * push_back inside the inner loop would change the vector while the loop walks through it, which is undefined.
// * accumulate(row.begin(), row.end(), 0) adds up a row in one call. The type of the 0 is the type of the sum.
// <<< HIDE
