// lintv01 · The Longest Busy Stretch
//
// Each booking is a vector of two values, start and end. Times go up to 10^12: use `long long`.
#include "gym.hpp"

long long longest_busy_stretch(const vector<vector<long long>>& bookings) {
    if (bookings.empty()) return 0;
    auto xs = bookings;  // 1. sort by start (a copy: the caller's list stays as it is)
    sort(xs.begin(), xs.end());
    long long first = xs[0][0], far = xs[0][1];  // 2. open a group: where it starts, and its furthest end so far
    long long best = 0;
    for (size_t k = 1; k < xs.size(); ++k) {
        long long start = xs[k][0], end = xs[k][1];
        // 3. gap or no gap? A gap finishes the group: let its length compete for `best`, then open a new
        //    group with this booking. Without a gap, extend the group.
        // >>> SOLUTION
        if (start > far) {
            best = max(best, far - first);
            first = start;
            far = end;
        } else {
            far = max(far, end);
        }
        // <<< SOLUTION
    }
    // 4. close the last group: return the best length, this group included.
    // >>> SOLUTION
    return max(best, far - first);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) time (the sort), O(n) extra space for the sorted copy.
// * max needs two arguments of the same type. max(best, far - first) works because both are long long; max(0, far -
//   first) does not compile, max(0LL, far - first) does.
// * vector compares item by item, so the plain sort orders by start and then by end. With your own rule use <:
//   [](auto& a, auto& b) { return a[0] < b[0]; }. A rule with <= is undefined behaviour in sort.
// * const auto& in a loop over intervals saves a copy, and an allocation, per booking. A vector<pair<long long, long
//   long>> or a small struct stores the times side by side and sorts faster.
// * If the function may change the list, take the parameter by reference and sort it directly. Ask before you do that.
// <<< HIDE
