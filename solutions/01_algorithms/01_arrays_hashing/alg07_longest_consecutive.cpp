// alg07 · Longest Consecutive Sequence
#include "gym.hpp"

int longest_consecutive(const vector<int>& nums) {
    // >>> SOLUTION
    unordered_set<int> present(nums.begin(), nums.end());
    int best = 0;
    for (int v : present) {  // the set, not nums: a repeated run start must not repeat the walk
        if (present.contains(v - 1)) continue;  // v is inside a run; the walk from the run's start will count it
        int end = v + 1;
        while (present.contains(end)) ++end;
        best = max(best, end - v);
    }
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * contains is new in C++20. Before that: present.count(v - 1), or find(v - 1) != present.end().
// * v - 1 overflows for INT_MIN and v + 1 for INT_MAX. The limits of 10^9 rule that out; otherwise use long long.
// * Do not insert into an unordered_set, or erase from it, while a range for goes over it: an insert may rehash and
//   make the iterators invalid. This loop only reads.
// * "O(1) on average" relies on the hash. The usual library hash of an int is the int itself, so an opponent can
//   choose numbers that all land in one bucket. Sorting is O(n log n) for every input.
// <<< HIDE
