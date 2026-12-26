// lpy12 · Rank Every Value
#include "gym.hpp"

vector<int> ranks(const vector<int>& nums) {
    // >>> SOLUTION
    vector<int> distinct = nums;  // a copy: nums keeps its order
    sort(distinct.begin(), distinct.end());
    distinct.erase(unique(distinct.begin(), distinct.end()), distinct.end());
    vector<int> result;
    result.reserve(nums.size());
    for (int x : nums) {
        // In a sorted vector without repeats, the position of a value is the number of smaller values. O(log n)
        auto it = lower_bound(distinct.begin(), distinct.end(), x);
        result.push_back(it - distinct.begin() + 1);
    }
    return result;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) for the sort, then n binary searches of O(log n) each: O(n log n) time, O(n) space.
// * unique only removes equal neighbours, so sort first. It does not shorten the vector: it returns the new end, and
//   erase cuts off the rest. Forgetting the erase is the usual bug.
// * lower_bound returns an iterator. Minus begin() it becomes an index.
// * set<int> also gives the different values in order. But lower_bound on a set returns an iterator without a position:
//   distance(s.begin(), it) walks there step by step, O(n).
// * find instead of lower_bound is right and scans: O(n) per value, O(n^2) in all.
// <<< HIDE
