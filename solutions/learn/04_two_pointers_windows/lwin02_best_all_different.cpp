// lwin02 · Largest Sum of k Different Values in a Row
//
// `None` is `nullopt` here. A sum can be larger than an `int` holds, so the answer is an `optional<long long>`.
#include "gym.hpp"

optional<long long> best_all_different(const vector<int>& nums, int k) {
    // >>> SOLUTION
    unordered_map<int, int> counts;  // value -> copies in the window
    long long total = 0;
    optional<long long> best;
    for (int i = 0; i < ssize(nums); ++i) {
        ++counts[nums[i]];  // add the entering item, to both parts of the state
        total += nums[i];
        if (i >= k) {  // take off the leaving item, from both parts
            int leaving = nums[i - k];
            if (--counts[leaving] == 0) counts.erase(leaving);  // a count of zero must go, or size() is too large
            total -= leaving;
        }
        // from i = k - 1 on the window holds k values. Before that it cannot hold k different ones.
        if (ssize(counts) == k && (!best || total > *best)) best = total;
    }
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(k) extra space. A new set for every stretch is O(n * k).
// * One loop instead of two: the window fills up during the first k rounds. That is also why k > n needs no test of its
//   own here: the map never reaches k keys. nums.begin() + k would be undefined behaviour then.
// * counts[leaving] is safe, because the value that leaves is in the map. In other places [] would insert it.
// * 40 000 values of up to 100 000 add up to more than 3 * 10^9, more than an int holds.
// * !best asks whether there is an answer yet, not whether it is 0. `if (best == 0)` would compare the number.
// <<< HIDE
