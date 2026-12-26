// alg27 · Search in a Rotated Sorted Array
#include "gym.hpp"

int search_rotated(const vector<int>& nums, int target) {
    // >>> SOLUTION
    int lo = 0, hi = ssize(nums) - 1;  // invariant: if target is present, it is in nums[lo..hi]
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] == target) return mid;
        if (nums[lo] <= nums[mid]) {  // nums[lo..mid] is sorted; <= because lo and mid can be the same index
            if (nums[lo] <= target && target < nums[mid]) hi = mid - 1;
            else lo = mid + 1;
        } else {  // nums[mid..hi] is sorted
            if (nums[mid] < target && target <= nums[hi]) lo = mid + 1;
            else hi = mid - 1;
        }
    }
    return -1;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * nums[lo] <= target < nums[mid] compiles in C++ and means something else: the first comparison gives a bool, and
//   that 0 or 1 is compared with nums[mid]. Write both comparisons and join them with &&.
// * ssize(nums) (C++20) is signed. nums.size() - 1 on an empty vector is a huge unsigned number.
// * The version with two searches uses the library well: find the index k of the minimum (alg28), choose the side, and
//   call lower_bound on [begin, begin + k) or [begin + k, end).
// * The standard library calls this operation std::rotate: rotate(v.begin(), v.begin() + k, v.end()) builds test data.
// <<< HIDE
