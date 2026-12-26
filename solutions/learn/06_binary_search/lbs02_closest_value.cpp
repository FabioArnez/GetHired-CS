// lbs02 · Closest Value in a Sorted List
//
// Every value and `x` fit in an `int`. The distance between two of them may need more than 32 bits. Write the loop
// yourself: do not call `lower_bound`.
#include "gym.hpp"

int closest_value(const vector<int>& nums, int x) {
    // >>> SOLUTION
    int n = nums.size();
    int lo = 0, hi = n;  // the first position whose value is at least x; n means "there is none"
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] >= x) hi = mid;  // mid passes: it could be the first such position
        else lo = mid + 1;             // mid is smaller than x, and so is everything to its left
    }
    // Everything to the left of lo is smaller than x, everything from lo on is at least x.
    // So the closest value is one of the two neighbours of the boundary.
    if (lo == 0) return nums.front();  // no value is smaller than x
    if (lo == n) return nums.back();   // no value is at least x
    long long to_below = 0LL + x - nums[lo - 1];
    long long to_above = 0LL + nums[lo] - x;
    return to_below <= to_above ? nums[lo - 1] : nums[lo];  // `<=`: a tie goes to the smaller value
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * The library version of the loop is `auto it = lower_bound(nums.begin(), nums.end(), x)`. Test it == begin() and
//   it == end() before you read *prev(it) and *it: both reads are undefined behaviour at the wrong end.
// * x - nums[lo - 1] is computed in int and can overflow, for example 2 * 10^9 - (-2 * 10^9). Starting the sum with
//   0LL makes the whole calculation 64 bits wide. A cast around the finished difference comes too late.
// * nums.size() is unsigned. The int n keeps the comparisons and the subtraction lo - 1 signed.
// * A set<int> has its own lower_bound member in O(log n). The free function lower_bound on set iterators is O(n).
// <<< HIDE
