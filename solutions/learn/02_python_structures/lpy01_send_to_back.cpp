// lpy01 · Send One Value to the Back
#include "gym.hpp"

vector<int> send_to_back(const vector<int>& items, int value) {
    vector<int> kept;  // 1. the values that stay in front, in their original order
    int moved = 0;     // 2. how many times `value` was passed over
    for (int x : items) {  // 3. one pass; the input is only read
        // 4. if x equals `value`, count it. Otherwise add x at the end of `kept`.
        // >>> SOLUTION
        if (x == value) ++moved;
        else kept.push_back(x);
        // <<< SOLUTION
    }
    // 5. return one vector: the kept values, followed by `value` repeated `moved` times.
    // >>> SOLUTION
    kept.insert(kept.end(), moved, value);
    return kept;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) extra space for the new vector.
// * insert(position, count, value) adds `count` copies in one step. At the end of the vector it moves nothing.
//   kept.resize(kept.size() + moved, value) does the same.
// * items.erase(it) moves everything behind `it` one place to the left. One erase per occurrence makes O(n^2).
// * The library: stable_partition(v.begin(), v.end(), [=](int x) { return x != value; }) does the whole exercise on a
//   copy v. `remove` alone does not: it moves the kept values to the front, and what stands behind them is unspecified.
// <<< HIDE
