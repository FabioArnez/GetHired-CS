// alg13 · Trapping Rain Water
//
// The total can be larger than 32 bits, so the answer is a `long long`. A single height fits in an `int`.
#include "gym.hpp"

long long trap(const vector<int>& heights) {
    // >>> SOLUTION
    int lo = 0, hi = ssize(heights) - 1;
    int left_max = 0, right_max = 0;  // highest bar seen in heights[..lo] and heights[hi..]
    long long water = 0;
    while (lo <= hi) {
        left_max = max(left_max, heights[lo]);
        right_max = max(right_max, heights[hi]);
        if (left_max <= right_max) {
            // Some bar on the right is at least left_max tall, so the level at lo is exactly left_max.
            water += left_max - heights[lo];
            ++lo;
        } else {  // the same from the other side
            water += right_max - heights[hi];
            --hi;
        }
    }
    return water;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * Check the limits: 10^5 bars with up to 10^5 units each make 10^10, too much for an int.
// * With `size_t hi = heights.size() - 1`, an empty vector gives a huge hi and the loop reads out of bounds. ssize is
//   signed, so hi is -1 and the loop does not start.
// * The version with two arrays is short with <numeric>: partial_sum with a max function gives the highest bar so
//   far, once from begin() and once from rbegin().
// * int + long long is computed as a long long, so `water +=` is safe. The difference of two heights fits in an int.
// <<< HIDE
