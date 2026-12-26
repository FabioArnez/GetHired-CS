// alg11 · 3Sum
//
// The sum of three values fits in an `int`.
#include "gym.hpp"

vector<vector<int>> three_sum(const vector<int>& nums) {
    // >>> SOLUTION
    vector<int> a = nums;  // a sorted copy
    sort(a.begin(), a.end());
    int n = a.size();
    vector<vector<int>> out;
    for (int i = 0; i < n - 2; ++i) {
        if (a[i] > 0) break;  // the smallest of the three is positive: the sum cannot be 0
        if (i > 0 && a[i] == a[i - 1]) continue;  // same first value as before: same triplets again
        int lo = i + 1, hi = n - 1;
        while (lo < hi) {
            int sum = a[i] + a[lo] + a[hi];
            if (sum < 0) {
                ++lo;
            } else if (sum > 0) {
                --hi;
            } else {
                out.push_back({a[i], a[lo], a[hi]});
                ++lo;
                --hi;
                while (lo < hi && a[lo] == a[lo - 1]) ++lo;  // skip copies of the second value
            }
        }
    }
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time, O(n) for the sorted copy, plus the output.
// * `i < a.size() - 2` is a trap: for fewer than two elements the unsigned result wraps around to a huge number, and
//   the loop reads out of bounds. Put the size in an int first, or write i + 2 < a.size().
// * With a parameter `vector<int> nums` (by value) the copy happens in the call, and a caller who no longer needs the
//   vector can std::move it in and save the copy.
// * Every triplet is a vector with its own allocation. array<int, 3> would store them next to each other.
// * A set<vector<int>> also removes duplicates, but it compares and allocates a lot. Skipping equal neighbours is
//   free.
// <<< HIDE
