// alg67 · Climbing Stairs
//
// The answer for `n` = 90 is about 4.7 * 10^18. That is too large for `int`, but it fits in `long long` (up to about
// 9.2 * 10^18), so no big integers are needed.
#include "gym.hpp"

long long climb_stairs(int n) {
    // >>> SOLUTION
    long long prev = 1, cur = 1;  // ways(0), ways(1)
    for (int i = 2; i <= n; ++i) {
        long long next = prev + cur;  // the last move was one step (from i - 1) or two steps (from i - 2)
        prev = cur;
        cur = next;
    }
    return cur;  // n = 0 and n = 1 skip the loop
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * int holds the answer up to n = 45, long long up to n = 91. Say the limit before you choose the type.
// * Signed overflow is undefined behaviour: the program may do anything, not only wrap around. For a count modulo
//   10^9 + 7, reduce after every addition.
// * Plain recursion with a cache needs a vector<long long> or an unordered_map that you pass along; there is nothing
//   like lru_cache in the standard library.
// * constexpr long long climb_stairs(int n) would let the compiler compute the answer for a constant n.
// <<< HIDE
