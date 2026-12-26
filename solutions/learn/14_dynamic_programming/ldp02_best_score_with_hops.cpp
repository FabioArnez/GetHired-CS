// ldp02 · Best Score with Hops of 2 or 3
//
// `None` is `nullopt` here.
#include "gym.hpp"

optional<int> best_hop_score(const vector<int>& cells) {
    // >>> SOLUTION
    int n = ssize(cells);
    vector<optional<int>> best(n);  // best[i]: the best score of a trip that ends on cell i, nullopt if there is none
    best[0] = cells[0];             // it starts on cell 0
    for (int i = 2; i < n; ++i) {   // left to right; cell 1 stays unreachable
        optional<int> before = best[i - 2];             // the last hop had length 2 ...
        if (i >= 3) before = max(before, best[i - 3]);  // ... or length 3; nullopt loses every max
        if (before) best[i] = *before + cells[i];
    }
    return best[n - 1];
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) space. Three variables would do.
// * An empty optional is smaller than every number, so max works on optionals and does what minus infinity does in
//   Python.
// * An int has no infinity. INT_MIN looks like one, but INT_MIN + cells[i] overflows for a negative number. If you
//   want a plain vector<int>, choose a value such as -1'000'000'000 that leaves room for the sums, and test for it.
// * *before reads the value of an optional. On an empty one that is undefined behaviour, so the if comes first.
// * best[i - 3] with i = 2 reads in front of the vector, without an error.
// <<< HIDE
