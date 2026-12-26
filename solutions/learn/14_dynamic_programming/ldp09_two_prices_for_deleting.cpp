// ldp09 · Two Prices for Deleting
#include "gym.hpp"

int cheapest_to_equal(const string& a, const string& b, int cost_a, int cost_b) {
    int n = ssize(a), m = ssize(b);
    // 1. the cell: dp[i][j] = the lowest price that makes the first i letters of a
    //    and the first j letters of b equal
    vector<vector<int>> dp(n + 1, vector<int>(m + 1));
    // 3. the base cases: one of the two prefixes is empty
    for (int i = 1; i <= n; ++i) {
        // column 0: the prefix of b is empty
        // >>> SOLUTION
        dp[i][0] = i * cost_a;
        // <<< SOLUTION
    }
    for (int j = 1; j <= m; ++j) {
        // row 0: the prefix of a is empty
        // >>> SOLUTION
        dp[0][j] = j * cost_b;
        // <<< SOLUTION
    }
    // 4. the order: row by row, so the cells above and to the left are filled
    for (int i = 1; i <= n; ++i) {
        for (int j = 1; j <= m; ++j) {
            if (a[i - 1] == b[j - 1]) {
                dp[i][j] = dp[i - 1][j - 1];  // 2. equal last letters: keep both, pay nothing
            } else {
                // 2. different last letters: delete one of them. Each way has its own
                //    neighbouring cell and its own price. Take the cheaper.
                // >>> SOLUTION
                dp[i][j] = min(dp[i - 1][j] + cost_a, dp[i][j - 1] + cost_b);
                // <<< SOLUTION
            }
        }
    }
    return dp[n][m];  // 5. the answer: both whole words
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * m) time and space.
// * vector<vector<int>> dp(n + 1, vector<int>(m + 1)) copies the second argument n + 1 times. The rows are
//   independent, unlike [[0] * m] * n in Python.
// * An empty word is no special case: n = 0 gives a table with one row, and the loops over i run zero times.
// * Take the words by const reference. By value, every call would copy both of them.
// * The prices reach at most 500 * 1000 for each word, so an int is large enough. Say it, because with other limits
//   it is not.
// <<< HIDE
