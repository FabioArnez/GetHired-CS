// alg26 · First and Last Position of a Target
//
// Write the binary search yourself: lower_bound and upper_bound would do the whole exercise.
#include "gym.hpp"

vector<int> search_range(const vector<int>& nums, int target) {
    // >>> SOLUTION
    // First index whose value is >= x (nums.size() if there is none).
    auto first_at_least = [&](long long x) {
        int lo = 0, hi = nums.size();
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            if (nums[mid] < x) lo = mid + 1;
            else hi = mid;
        }
        return lo;
    };
    int first = first_at_least(target);
    if (first == ssize(nums) || nums[first] != target) return {-1, -1};
    return {first, first_at_least(target + 1LL) - 1};
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * The library versions: lower_bound returns the first position >= target, upper_bound the first > target, and
//   equal_range both. They return iterators: subtract nums.begin() for an index.
// * lo + (hi - lo) / 2 does not overflow; (lo + hi) / 2 can, once the array has more than 2^30 elements.
// * target + 1 overflows for the largest int, so the search takes a long long.
// * Pass nums by const reference: a copy of the vector is O(n) and hides the O(log n).
// <<< HIDE
