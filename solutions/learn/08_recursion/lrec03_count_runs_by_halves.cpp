// lrec03 · Count the Runs, by Halves
#include "gym.hpp"

int count_runs(const vector<int>& nums, int lo, int hi) {
    if (lo == hi) return 1;  // 1. base case: one value is one run
    int mid = lo + (hi - lo) / 2;
    // 2. smaller calls: the runs of the left half and the runs of the right half.
    // >>> SOLUTION
    int left = count_runs(nums, lo, mid);
    int right = count_runs(nums, mid + 1, hi);
    // <<< SOLUTION
    // 3. one step: join the two answers into the answer for lo to hi.
    // >>> SOLUTION
    if (nums[mid] == nums[mid + 1]) return left + right - 1;  // one run crosses the cut: both halves counted it
    return left + right;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time for 2n - 1 calls, O(log n) stack: 100,000 values need 18 frames.
// * The `&` in `const vector<int>& nums` decides the cost. Without it every one of the 2n - 1 calls copies the whole
//   vector: O(n^2) time, and nothing in the answers shows it.
// * span<const int> (C++20) is a view that can be cut without copying: nums.first(k), nums.subspan(k). The two
//   positions lo and hi do the same job.
// * nums[mid + 1] exists because lo < hi, so mid < hi. An empty range (lo > hi) has no answer here: the calls would
//   go on until the stack is full, and the program crashes.
// * The loop version: 1 + the number of i in lo + 1 .. hi with nums[i] != nums[i - 1].
// <<< HIDE
