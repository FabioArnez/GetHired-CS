// ltwo04 · Count the Triangles
#include "gym.hpp"

int count_triangles(const vector<int>& lengths) {
    // >>> SOLUTION
    vector<int> a = lengths;  // a copy to sort: the caller's vector stays as it is
    sort(a.begin(), a.end());
    int count = 0;
    for (int k = ssize(a) - 1; k > 1; --k) {  // fix one: the longest of the three
        int lo = 0, hi = k - 1;               // two pointers on the rest, the stretch to its left
        while (lo < hi) {
            if (a[lo] + a[hi] > a[k]) {
                // a[lo] is the shortest partner of a[hi]. If these two beat a[k], so does a[hi] with
                // every position from lo to hi - 1: hi - lo triangles, and hi is finished.
                count += hi - lo;
                --hi;
            } else {
                ++lo;  // too short even with its longest partner a[hi]: lo is finished
            }
        }
    }
    return count;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) for the sort plus O(n^2) for the walks: O(n^2). O(n) extra space for the copy.
// * The parameter could be vector<int> lengths, by value: the call then makes the copy, and you sort the parameter.
// * With n = 2000 there are at most 1,331,334,000 triples, which just fits in an int. From n = 2346 on it does not:
//   then count must be a long long.
// * a[lo] + a[hi] overflows for lengths above 2^30. Then test a[lo] > a[k] - a[hi], which cannot overflow, because all
//   lengths are positive.
// * sort is O(n log n) in the worst case and needs no extra array, unlike Python's sorted, which returns a new list.
// <<< HIDE
