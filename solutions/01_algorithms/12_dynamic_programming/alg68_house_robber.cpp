// alg68 · House Robber
//
// C++ has no recursion limit that raises an exception: a recursion that is too deep overflows the stack and ends the
// program. The aim stays the same, a loop.
#include "gym.hpp"

int rob(const vector<int>& nums) {
    // >>> SOLUTION
    // best: the largest total of all houses seen so far; before: the same without the last one of them.
    int before = 0, best = 0;
    for (int x : nums) {
        int with_x = before + x;  // taking this house rules out the previous one
        before = best;
        best = max(best, with_x);
    }
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * The total is at most 10^5 * 10^4 = 10^9, which fits in an int. Say so: with values up to 10^5 you would need
//   long long.
// * max takes two arguments of the same type. max(best, 0LL) does not compile when best is an int.
// * The stack of the main thread is often 8 MB (1 MB on Windows), and a recursive call takes some dozens of bytes or
//   more. 10^5 levels may work on one computer and crash on another.
// * With a dp table, dp[1] = nums[0] reads outside an empty vector: undefined behaviour. Two variables avoid the case.
// <<< HIDE
