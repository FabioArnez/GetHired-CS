// lhash03 · Count the Pairs of Equal Values
//
// The answer can be larger than an `int` holds, so the function returns a `long long`.
#include "gym.hpp"

long long equal_pairs(const vector<int>& nums) {
    unordered_map<int, int> counts;  // 1. create the memory: value -> copies seen so far
    long long pairs = 0;
    for (int x : nums) {  // 2. walk the input once
        // 3. ask the memory first: every earlier copy of x makes one pair with this x.
        // >>> SOLUTION
        pairs += counts[x];  // 0 for a value that is new
        // <<< SOLUTION
        // 4. then remember the current value: there is one more copy of x now.
        // >>> SOLUTION
        ++counts[x];
        // <<< SOLUTION
    }
    return pairs;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(m) space for m distinct values.
// * counts[x] inserts a missing key with the value 0. That is a trap in a search, and exactly right in a count: no
//   test for a missing key is needed. pairs += counts[x]++; does both steps with one lookup.
// * 100 000 equal values make about 5 * 10^9 pairs, more than twice what an int holds. Each count fits in an int; only
//   the sum of the counts does not.
// * With the formula c * (c - 1) / 2 per count, the product is computed in the type of c. Write 1LL * c * (c - 1) / 2
//   when c is an int, or it overflows before the result is widened.
// <<< HIDE
