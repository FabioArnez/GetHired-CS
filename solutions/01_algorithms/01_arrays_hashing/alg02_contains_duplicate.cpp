// alg02 · Contains Duplicate
#include "gym.hpp"

bool contains_duplicate(const vector<int>& nums) {
    // >>> SOLUTION
    unordered_set<int> seen;
    for (int x : nums)
        if (!seen.insert(x).second) return true;  // x was there already: no need to look at the rest
    return false;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * insert returns a pair (iterator, was it new?), so one lookup both checks and stores. contains followed by insert
//   does the work twice.
// * Sorting alternative: copy the vector, sort it, and call adjacent_find. O(n log n), but the numbers lie next to
//   each other in memory, while every element of an unordered_set is a separate allocation. Offer to measure both.
// * `unordered_set<int>(nums.begin(), nums.end()).size() < nums.size()` is shorter, but it never stops early.
// * std::set is a tree: O(log n) per insert. Take it only when you need the order.
// <<< HIDE
