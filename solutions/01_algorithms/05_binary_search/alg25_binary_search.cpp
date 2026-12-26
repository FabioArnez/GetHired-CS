// alg25 · Binary Search
//
// Write the search yourself: do not use `lower_bound`, `binary_search`, `equal_range` or `find`.
#include "gym.hpp"

int search(const vector<int>& nums, int target) {
    // >>> SOLUTION
    int lo = 0, hi = ssize(nums) - 1;  // invariant: if target is present, its index is in [lo, hi]
    while (lo <= hi) {                 // the closed range [lo, hi] is not empty
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] == target) return mid;
        if (nums[mid] < target) lo = mid + 1;  // target is right of mid
        else hi = mid - 1;                     // target is left of mid
    }
    return -1;  // the range is empty: target is not there
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * (lo + hi) / 2 overflows once lo + hi passes 2^31 - 1, and signed overflow is undefined behaviour.
//   lo + (hi - lo) / 2 is safe, and so is std::midpoint(lo, hi) from <numeric> (C++20).
// * With size_t for hi, an empty vector gives nums.size() - 1 = 2^64 - 1, and hi = mid - 1 wraps when mid is 0.
//   Use a signed type here, or a half-open range [lo, hi), which never subtracts.
// * The library: binary_search only says yes or no. For the position, use lower_bound and then check that the iterator
//   is not end() and that it points to the target.
// * Take the vector by const reference: a copy costs O(n), which is more than the whole search.
// <<< HIDE
