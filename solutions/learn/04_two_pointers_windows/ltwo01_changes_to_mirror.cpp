// ltwo01 · Changes Needed to Read the Same Both Ways
#include "gym.hpp"

int changes_needed(const vector<int>& nums) {
    int lo = 0, hi = ssize(nums) - 1;  // one pointer at each end
    int changes = 0;
    while (lo < hi) {  // a pair needs two different positions
        // 1. look at the two ends: if the two values differ, count one replacement.
        // >>> SOLUTION
        if (nums[lo] != nums[hi]) ++changes;
        // <<< SOLUTION
        // 2. move what is finished. Each position has one partner only, its mirror image.
        // >>> SOLUTION
        ++lo;
        --hi;
        // <<< SOLUTION
    }
    return changes;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time (n / 2 rounds), O(1) extra space.
// * int hi = ssize(nums) - 1 is -1 for an empty list, and the loop does not run. size_t hi = nums.size() - 1 is a
//   huge number there, and the loop would read far outside the vector.
// * An index from both sides needs no second pointer: for (int i = 0; i < n / 2; ++i) compares nums[i] with
//   nums[n - 1 - i].
// * vector<int> back(nums.rbegin(), nums.rend()) builds a reversed copy, which is the O(n) memory to avoid. The
//   iterators rbegin() and rend() alone copy nothing: inner_product or mismatch can walk them next to begin().
// <<< HIDE
