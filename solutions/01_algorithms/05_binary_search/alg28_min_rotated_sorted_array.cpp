// alg28 · Minimum of a Rotated Sorted Array
#include "gym.hpp"

int find_min(const vector<int>& nums) {
    // >>> SOLUTION
    int lo = 0, hi = ssize(nums) - 1;  // invariant: the index of the minimum is in [lo, hi]
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] > nums[hi]) lo = mid + 1;  // the drop is after mid, so the minimum is too
        else hi = mid;                           // nums[mid..hi] is sorted: mid may be the minimum itself
    }
    return nums[lo];
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * Integer division rounds down, so mid < hi as long as lo < hi. Therefore hi = mid always makes the range smaller,
//   and nums[mid] is never compared with itself.
// * *min_element(nums.begin(), nums.end()) is the O(n) baseline. It returns an iterator, hence the star.
// * The library can do the binary search too: partition_point(nums.begin(), nums.end(), [&](int x) { return x >
//   nums.back(); }) returns an iterator to the minimum. It needs a condition that is true first and false afterwards.
// * On an empty vector, nums[lo] and nums.back() are undefined behaviour. State the precondition, or check and throw.
// <<< HIDE
