// alg10 · Two Sum on a Sorted Array
//
// Values and target need 64 bits, so they are `long long`; the sum of any two values fits as well. The answer is
// `{i, j}`. O(1) extra space means: no `unordered_map`, no `set`, no copy of `nums`.
#include "gym.hpp"

vector<int> two_sum_sorted(const vector<long long>& nums, long long target) {
    // >>> SOLUTION
    int lo = 0, hi = ssize(nums) - 1;
    while (lo < hi) {
        long long sum = nums[lo] + nums[hi];
        if (sum == target) return {lo, hi};
        if (sum < target) ++lo;  // nums[lo] + (anything <= nums[hi]) is too small: nums[lo] is useless
        else --hi;               // nums[hi] + (anything >= nums[lo]) is too big: nums[hi] is useless
    }
    throw invalid_argument("no pair sums to target");
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * `int sum = nums[lo] + nums[hi]` cuts the 64-bit sum to 32 bits without an error. Compile with -Wconversion.
// * If the sum itself might not fit in 64 bits, add as __int128 or with __builtin_add_overflow. Comparing nums[lo]
//   with target - nums[hi] does not help: the subtraction can overflow too.
// * The vector is read from both ends in order, which suits the cache. In practice this is much faster than a hash
//   table with the same O(n).
// * A pair<int, int> or array<int, 2> as the return type would avoid the allocation of a vector.
// <<< HIDE
