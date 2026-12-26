// lbs04 · The k-th Missing Number
//
// All values, `k` and the answer fit in an `int`.
#include "gym.hpp"

int kth_missing(const vector<int>& nums, int k) {
    // >>> SOLUTION
    // missing(i) = nums[i] - (i + 1): how many positive integers smaller than nums[i] are not in the list.
    // It never gets smaller as i grows, so "missing(i) >= k" runs no, ..., no, yes, ..., yes.
    int lo = 0, hi = nums.size();  // nums.size() means "no position passes": the answer is beyond the last value
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] - (mid + 1) >= k) hi = mid;  // k or more are missing in front: the answer is smaller
        else lo = mid + 1;                         // fewer than k are missing in front: the answer is larger
    }
    // Exactly lo values of the list are smaller than the answer. Counting from 1 up to the answer you pass
    // those lo values and k missing numbers, the answer being the k-th.
    return k + lo;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * k + lo is at most 10^9 + 10^5 and fits in an int. Without the limits, return long long.
// * Keep mid signed. With size_t mid, the expression nums[mid] - (mid + 1) is unsigned: it is right only as long as
//   it does not go below 0, and the comparison with a signed k converts k as well.
// * lower_bound compares values and never sees a position, so it does not fit here. With the header <ranges>,
//   ranges::partition_point(views::iota(0, n), ...) searches the positions instead.
// * The form `return k + lo` needs no special case for an empty list or for an answer beyond the last value. A
//   formula that starts from nums[lo - 1] needs both.
// <<< HIDE
