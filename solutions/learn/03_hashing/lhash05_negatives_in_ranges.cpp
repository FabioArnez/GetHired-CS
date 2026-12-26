// lhash05 · How Many Negatives in Each Range
//
// A question is a `pair<int, int>`: `first` is `lo` and `second` is `hi`.
#include "gym.hpp"

vector<int> negatives_in_ranges(const vector<int>& nums, const vector<pair<int, int>>& questions) {
    // 1. build the table once: prefix[k] = how many of the first k values are negative
    vector<int> prefix{0};  // none of the first 0 values is negative
    for (int x : nums) {
        // add the next entry: the previous entry, plus 1 if x is negative
        // >>> SOLUTION
        prefix.push_back(prefix.back() + (x < 0 ? 1 : 0));
        // <<< SOLUTION
    }

    // 2. subtract two entries: one subtraction answers one question
    vector<int> answers;
    for (auto [lo, hi] : questions) {
        // append the count for positions lo..hi, both included
        // >>> SOLUTION
        answers.push_back(prefix[hi + 1] - prefix[lo]);
        // <<< SOLUTION
    }
    return answers;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) to build the table, O(1) per question, O(n) extra space.
// * The brackets around (x < 0 ? 1 : 0) are needed: + binds more tightly than ?:, so without them the sum becomes the
//   condition. prefix.back() + (x < 0) also works, because a bool counts as 0 or 1.
// * prefix[lo - 1] with lo = 0 is prefix[-1]: outside the vector, which is undefined behaviour. The leading 0 of the
//   table is what makes that index unnecessary.
// * A count never exceeds nums.size(), so int is enough. Prefix sums of the values themselves often need long long.
// <<< HIDE
