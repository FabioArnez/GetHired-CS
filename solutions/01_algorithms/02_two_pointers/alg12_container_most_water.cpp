// alg12 · Container With Most Water
//
// Every area fits in an `int`.
#include "gym.hpp"

int max_area(const vector<int>& heights) {
    // >>> SOLUTION
    int lo = 0, hi = ssize(heights) - 1;
    int best = 0;
    while (lo < hi) {
        best = max(best, (hi - lo) * min(heights[lo], heights[hi]));
        // The shorter line limits the height. With any line in between it gets a narrower container that is at most as
        // tall, so it cannot beat the area just recorded.
        if (heights[lo] < heights[hi]) ++lo;
        else --hi;
    }
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * Compute the largest product from the limits: 10^5 * 10^4 = 10^9 fits in an int (about 2.1 * 10^9). With heights
//   up to 10^5 it would not, and `long long area = (hi - lo) * h` would still be wrong: both factors are int, so the
//   product is computed as an int first. Cast one factor.
// * max and min need two arguments of the same type: max(best, 1LL * x) with an int best does not compile.
// * heights[i] does not check i; heights.at(i) throws when i is out of range. [] is fine when you can name the
//   invariant that keeps the index valid: here 0 <= lo < hi < n.
// <<< HIDE
