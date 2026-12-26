// ldp08 · The Longest Stretch That Occurs Twice
#include "gym.hpp"

int longest_repeat(const string& s) {
    // >>> SOLUTION
    int n = ssize(s);
    // dp[i][j], for i < j: the length of the longest stretch that ends with the i-th letter of s and, a second
    // time, with the j-th letter. Row 0 and column 0 stand for "no letters yet" and stay 0.
    vector<vector<int>> dp(n + 1, vector<int>(n + 1));
    int best = 0;
    for (int i = 1; i <= n; ++i) {
        for (int j = i + 1; j <= n; ++j) {  // j > i: a position is never compared with itself
            if (s[i - 1] == s[j - 1]) {
                dp[i][j] = dp[i - 1][j - 1] + 1;
                best = max(best, dp[i][j]);
            }
        }
    }
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time and space. Two rows bring the space to O(n).
// * The table is a vector of vectors: n + 1 separate blocks of memory. One vector<int> of (n + 1) * (n + 1) cells
//   with the index i * (n + 1) + j is faster for large tables.
// * An array on the stack, int dp[601][601], takes 1.4 MB of about 8 MB. It is not filled with zeros, and a larger
//   one stops the program.
// * With one row: walk j downwards and write row[j] = equal ? row[j - 1] + 1 : 0. The else is needed then, because
//   the cell still holds the value of the row above.
// <<< HIDE
