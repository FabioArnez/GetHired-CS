// alg53 · Interval List Intersections
#include "gym.hpp"

vector<vector<int>> interval_intersection(const vector<vector<int>>& first, const vector<vector<int>>& second) {
    // >>> SOLUTION
    vector<vector<int>> out;
    size_t i = 0, j = 0;
    while (i < first.size() && j < second.size()) {
        const auto &a = first[i], &b = second[j];
        int lo = max(a[0], b[0]), hi = min(a[1], b[1]);
        if (lo <= hi) out.push_back({lo, hi});  // lo == hi: closed intervals that meet in one point
        // Drop the interval that ends first: everything later in the other list starts after its end.
        if (a[1] < b[1]) ++i;
        else ++j;
    }
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(m + n) time, O(1) extra space besides the output.
// * `const auto &a = first[i], &b = second[j];` needs the & on both names. Without the second one, b is a copy, with
//   an allocation in every step.
// * Only comparisons, no arithmetic: endpoints at the limits of int are safe. A test such as hi - lo >= 0 can
//   overflow.
// * If the lists come from files or the network, write the same loop with two iterators (input iterators are enough,
//   because it never goes back).
// * In an interface of your own, struct Interval { int start, end; } says more than a vector<int> and cannot have the
//   wrong length.
// <<< HIDE
