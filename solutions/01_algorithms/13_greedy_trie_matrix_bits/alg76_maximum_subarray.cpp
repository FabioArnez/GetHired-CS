// alg76 · Maximum Subarray (Kadane)
#include "gym.hpp"

int max_subarray(const vector<int>& nums) {
    // >>> SOLUTION
    int best = nums[0];  // not 0: the subarray must not be empty, and all values may be negative
    int cur = 0;         // the best sum of a subarray that ends just before x (0: start afresh)
    for (int x : nums) {
        cur = max(x, cur + x);  // extend that subarray, or restart at x when it only drags the sum down
        best = max(best, cur);
    }
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * The largest sum here is 10^5 * 10^4 = 10^9: it fits in an int. With values up to 10^9, use long long for cur and
//   best, and write max<long long>(x, cur + x), because max wants two arguments of one type.
// * Starting best at INT_MIN also works, since best is only compared. Never add to INT_MIN: a negative number
//   overflows.
// * nums[0] on an empty vector is undefined behaviour. The problem rules it out; say so, or throw.
// * With running totals from partial_sum the answer is the largest prefix minus the smallest one before it. That
//   costs O(n) memory unless you keep the minimum as you go.
// <<< HIDE
