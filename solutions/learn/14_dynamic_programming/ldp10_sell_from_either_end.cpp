// ldp10 · Sell From Either End
#include "gym.hpp"

int best_sale(const vector<int>& prices) {
    // >>> SOLUTION
    int n = ssize(prices);
    if (n == 0) return 0;
    // dp[i][j] = the most that the cheeses i..j can still earn when they are what is left on the shelf
    vector<vector<int>> dp(n, vector<int>(n));
    for (int i = 0; i < n; ++i) dp[i][i] = n * prices[i];  // the last cheese is sold in week n
    for (int length = 2; length <= n; ++length) {  // shorter stretches first
        int week = n - length + 1;                 // n - length cheeses are gone, so this is the next sale
        for (int i = 0; i + length <= n; ++i) {
            int j = i + length - 1;
            int sell_left = week * prices[i] + dp[i + 1][j];
            int sell_right = week * prices[j] + dp[i][j - 1];
            dp[i][j] = max(sell_left, sell_right);
        }
    }
    return dp[0][n - 1];  // the whole shelf
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time and space.
// * The test for n == 0 is needed: dp[0][n - 1] would read a row that does not exist, and nothing would be raised.
// * The total is at most 1000 * (1 + 2 + ... + 400), about 80 million, so an int is large enough.
// * The same table can be filled with i from n - 1 down to 0 and j from i + 1 up. The inner loop then walks along one
//   row, which is faster than walking along a diagonal, because the cells of a row lie next to each other in memory.
// * Written as a recursion with a memory, the calls are n deep. For 400 cheeses that is no problem in C++.
// <<< HIDE
