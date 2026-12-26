// ldp01 · Stepping Stones with Longer Jumps
#include "gym.hpp"

int cheapest_crossing(const vector<int>& heights, int k) {
    int n = ssize(heights);
    vector<int> dp(n);  // 1. what a cell means: dp[i] is the cheapest cost of getting from stone 0 to stone i
    // 3. where it starts: dp[0] = 0 is there already, you stand on stone 0 for nothing
    for (int i = 1; i < n; ++i) {  // 4. the order: left to right
        // 2. which earlier cells it needs: the last jump came from one of the k stones before stone i
        //    (fewer near the start). Set dp[i] to the cheapest of those ways.
        // >>> SOLUTION
        int best = INT_MAX;
        for (int j = 1; j <= min(k, i); ++j) best = min(best, dp[i - j] + abs(heights[i] - heights[i - j]));
        dp[i] = best;
        // <<< SOLUTION
    }
    // 5. where the answer is: return it.
    // >>> SOLUTION
    return dp[n - 1];
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * k) time, O(n) space.
// * vector<int> dp(n) starts with zeros. A cell that must not count until it is filled needs INT_MAX.
// * INT_MAX is only compared here. dp[i - j] always holds a real cost, so the addition cannot overflow. In a table
//   where some cells stay at INT_MAX, INT_MAX + 1 would.
// * Without min(k, i), dp[i - j] would read in front of the vector. That is undefined behaviour: often a wrong
//   number, and no error.
// * min needs two values of the same type. With size_t i and int k it does not compile, one more reason for int n =
//   ssize(heights).
// <<< HIDE
