// ltwo02 · Count the Pairs Within a Limit
//
// The answer can be about 2 * 10^10, so the function returns a `long long`.
#include "gym.hpp"

long long count_pairs_within(const vector<int>& nums, int limit) {
    // >>> SOLUTION
    int lo = 0, hi = ssize(nums) - 1;
    long long count = 0;
    while (lo < hi) {
        if (nums[lo] + nums[hi] <= limit) {
            // nums[hi] is the largest partner of nums[lo]. If it fits, so does every position
            // from lo + 1 to hi: that is hi - lo pairs, counted without looking at them.
            count += hi - lo;
            ++lo;
        } else {
            --hi;  // too much even with the smallest partner: no pair with hi fits
        }
    }
    return count;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time (n - 1 rounds), O(1) extra space.
// * Only the count needs 64 bits. hi - lo is an int and is widened when it is added. The formula n * (n - 1) / 2 with
//   an int n overflows before anything is widened: write 1LL * n * (n - 1) / 2.
// * nums[lo] + nums[hi] is an int as well. If the values may lie near 2^31, add them as 1LL * nums[lo] + nums[hi].
// * A brute force in C++ looks at about 10^9 pairs in a second. For n = 200 000 there are 2 * 10^10 of them.
// * The version with a binary search per value uses upper_bound(nums.begin() + i + 1, nums.end(), limit - nums[i]).
// <<< HIDE
