// lpy11 · Players Ahead on the Leaderboard
//
// `new` is a keyword of C++, so the parameter is called `score`.
#include "gym.hpp"

int players_ahead(const vector<int>& scores, int score) {
    int lo, hi;
    // 1. Set the range: give `lo` and `hi` their starting values. The answer is somewhere from lo to hi,
    //    both included.
    // >>> SOLUTION
    lo = 0;
    hi = ssize(scores);
    // <<< SOLUTION
    while (lo < hi) {                  // 2. loop while more than one answer is possible
        int mid = lo + (hi - lo) / 2;  // 3. look at the middle
        // 4. Throw away a half. Whichever branch runs, the range must get smaller.
        // >>> SOLUTION
        if (scores[mid] > score) lo = mid + 1;  // mid is ahead, and so is everything to its left
        else hi = mid;                          // mid is not ahead: it could be the answer, so keep it
        // <<< SOLUTION
    }
    return lo;  // 5. lo == hi: the number of scores ahead of `score`
}

// >>> HIDE
// Notes
// -----
// Complexity: the range halves every round: O(log n) time, O(1) space.
// * The library: lower_bound(scores.begin(), scores.end(), score, greater<int>()) - scores.begin(). The comparator must
//   describe the order in which the vector is sorted, here downwards. Without it the result is meaningless, and no
//   error tells you.
// * partition_point(scores.begin(), scores.end(), [=](int s) { return s > score; }) says it more directly: the first
//   position where the answer is no.
// * lo + (hi - lo) / 2 cannot overflow, and (lo + hi) / 2 can, for more than about 10^9 elements.
// * With `const vector<int> scores` (no &) every call copies the whole board: O(n), and the binary search is worth
//   nothing.
// <<< HIDE
