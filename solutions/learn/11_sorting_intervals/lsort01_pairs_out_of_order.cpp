// lsort01 · Pairs Out of Order
//
// 100,000 values in descending order have about 5 * 10^9 pairs out of order: the counts are `long long`.
// The tuple `(list, count)` is a `pair`. The tests run their own copy of the first two functions around your
// `merge_and_count`; they stand here to show where it is called.
#include "gym.hpp"

pair<vector<int>, long long> merge_and_count(const vector<int>& left, const vector<int>& right);

// The sorted values of `nums`, and its number of pairs that are out of order.
pair<vector<int>, long long> sort_and_count(const vector<int>& nums) {
    if (nums.size() <= 1) return {nums, 0};                          // base case: nothing to sort, no pair
    auto cut = nums.begin() + nums.size() / 2;                       // 1. split
    auto [left, inside_left] = sort_and_count({nums.begin(), cut});  // 2. sort the halves, and count inside each
    auto [right, inside_right] = sort_and_count({cut, nums.end()});
    auto [merged, across] = merge_and_count(left, right);  // 3. merge, and count the pairs across the cut
    return {merged, inside_left + inside_right + across};
}

long long out_of_order(const vector<int>& nums) { return sort_and_count(nums).second; }

pair<vector<int>, long long> merge_and_count(const vector<int>& left, const vector<int>& right) {
    vector<int> out;
    long long count = 0;
    size_t i = 0, j = 0;
    while (i < left.size() && j < right.size()) {
        bool take_left;
        // Compare the two fronts: `take_left` must be true when the front of `left` is the one to move.
        // Mind the tie.
        // >>> SOLUTION
        take_left = left[i] <= right[j];
        // <<< SOLUTION
        if (take_left) {
            out.push_back(left[i]);
            ++i;
        } else {
            out.push_back(right[j]);
            ++j;
            // The value that was moved stood behind all of `left` in the input. With how many values of
            // `left` did it form a pair that is out of order? Add that number to `count`.
            // >>> SOLUTION
            count += left.size() - i;
            // <<< SOLUTION
        }
    }
    out.insert(out.end(), left.begin() + i, left.end());  // one list has run out: copy the rest of the other
    out.insert(out.end(), right.begin() + j, right.end());
    return {out, count};
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) time and O(n) extra space, the cost of merge sort.
// * An int count is too small from about 65,536 values in descending order on: n * (n - 1) / 2 passes 2^31. Say this
//   in an interview before you are asked.
// * left.size() - i is unsigned. Here it cannot go below 0, because the loop has just checked i < left.size().
// * The library has the merge as merge(..) and inplace_merge(..), and stable_sort uses the same tie rule. None of
//   them counts, so the loop is written by hand.
// * This version builds new vectors at each level. The usual improvement: one extra buffer for the whole sort, and
//   index ranges instead of copies of the halves.
// * out.reserve(left.size() + right.size()) saves the moves of a growing vector.
// <<< HIDE
