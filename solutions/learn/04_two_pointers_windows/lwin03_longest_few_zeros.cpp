// lwin03 · Longest Stretch With At Most k Zeros
#include "gym.hpp"

int longest_few_zeros(const vector<int>& nums, int k) {
    int left = 0;
    int zeros = 0;  // the window state: how many zeros are inside nums[left..right]
    int best = 0;
    for (int right = 0; right < ssize(nums); ++right) {
        // 1. grow: take nums[right] into the window state
        // >>> SOLUTION
        if (nums[right] == 0) ++zeros;
        // <<< SOLUTION
        // 2. shrink: while the window holds more than k zeros, take nums[left] out and move left
        // >>> SOLUTION
        while (zeros > k) {
            if (nums[left] == 0) --zeros;
            ++left;
        }
        // <<< SOLUTION
        // 3. record: the window is valid again, and it is the longest valid one that ends at right
        best = max(best, right - left + 1);
    }
    return best;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, because left only moves forward. O(1) extra space.
// * With k = 0 the window can be empty: left is right + 1 and the length is 0. With int that is simply 0. With size_t,
//   right - left wraps around to a huge number, and the + 1 brings it back to 0. It works, but only just.
// * A bool counts as 0 or 1, so the two tests can be zeros += nums[right] == 0; and zeros -= nums[left++] == 0;
//   The second line changes two variables at once, which is easy to get wrong in an interview.
// * max needs two arguments of the same type: max(best, ssize(nums) - left) does not compile with an int best.
// <<< HIDE
