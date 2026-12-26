// lback01 · Codes With No Digit Twice in a Row
#include "gym.hpp"

vector<vector<int>> codes(int n, int m) {
    vector<vector<int>> result;
    vector<int> path;  // ONE list for the whole search

    function<void()> extend = [&]() {
        if (ssize(path) == n) {
            // Record: the path is complete.
            // >>> SOLUTION
            result.push_back(path);  // push_back stores a copy: the search goes on changing `path`
            // <<< SOLUTION
            return;
        }
        for (int d = 1; d <= m; ++d) {  // which digit goes at position path.size()?
            // The rule: leave out `d` when the digit before it is the same.
            // >>> SOLUTION
            if (!path.empty() && path.back() == d) continue;
            // <<< SOLUTION
            // Choose, explore, undo.
            // >>> SOLUTION
            path.push_back(d);  // choose
            extend();           // explore
            path.pop_back();    // undo
            // <<< SOLUTION
        }
    };

    extend();
    return result;
}

// >>> HIDE
// Notes
// -----
// Complexity: m * (m - 1)^(n - 1) codes for n >= 1, each copied in n steps. O(n) space besides the output.
// * The trap of the lesson, recording the list itself, does not exist here: push_back stores a copy. A vector of
//   references or pointers to `path` would bring it back.
// * back() on an empty vector is undefined behaviour and raises nothing. So the test for an empty path comes first.
// * [&] lets the lambda change path and result. With [=] it would hold copies of its own, which it may not even
//   change.
// * function<void()> gives the lambda a name that it can call from inside. Each call through it costs a little more
//   than a plain function call.
// <<< HIDE
