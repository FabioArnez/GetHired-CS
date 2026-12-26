// lsort02 · Smaller, Equal, Larger
//
// Change the vector you are given, and return the two boundaries as a `pair`.
#include "gym.hpp"

// gym: changes its arguments
pair<int, int> three_way(vector<int>& nums, int pivot) {
    // >>> SOLUTION
    int lo = 0, mid = 0, hi = nums.size();
    // [0, lo) is smaller, [lo, mid) is equal, [mid, hi) is not looked at yet, [hi, size) is larger
    while (mid < hi) {
        if (nums[mid] < pivot) {
            swap(nums[lo], nums[mid]);  // the value that comes back is equal to the pivot,
            ++lo;                       // or it is nums[mid] itself: either way it has been looked at
            ++mid;
        } else if (nums[mid] > pivot) {
            --hi;
            swap(nums[mid], nums[hi]);  // the value that comes back is unknown: mid stays
        } else {
            ++mid;
        }
    }
    return {lo, mid};
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * The parameter needs the &. Without it, the swaps change a copy and the caller's vector stays as it was.
// * swap(nums[lo], nums[mid]) with lo == mid is harmless. The swap trick with ^ is not: it would set the value to 0.
// * The same with the library, in two passes: auto a = partition(b, e, smaller than pivot), then partition(a, e,
//   equal to pivot). Both calls work in place and are O(n). They return iterators: a - nums.begin() is the boundary.
// * int hi = nums.size() makes the comparisons signed. With size_t it works too, because hi never goes below mid.
// <<< HIDE
