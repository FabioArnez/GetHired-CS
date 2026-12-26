// alg08 · Subarray Sum Equals K
//
// Within the constraints, every sum and the answer fit in an `int`.
#include "gym.hpp"

int subarray_sum(const vector<int>& nums, int k) {
    // >>> SOLUTION
    unordered_map<int, int> seen{{0, 1}};  // prefix sum -> how often; the empty prefix covers slices from index 0
    int total = 0, count = 0;
    for (int x : nums) {
        total += x;
        // Earlier prefixes P with total - P == k.
        if (auto it = seen.find(total - k); it != seen.end()) count += it->second;
        ++seen[total];  // after the lookup, so that we never count an empty slice
    }
    return count;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * count += seen[total - k] gives the same answer, but operator[] inserts every key it does not find: up to twice as
//   many entries, and more rehashing. find only looks.
// * Check the limits: 2 * 10^4 numbers give at most 2 * 10^8 slices, which fits. With 10^5 numbers it would be
//   5 * 10^9, and count would have to be a long long.
// * seen{{0, 1}} is a list with one pair. seen{0, 1} means something else and does not compile.
// * An insert can rehash, which invalidates iterators (pointers and references to elements survive). `it` is not used
//   after ++seen[total].
// <<< HIDE
