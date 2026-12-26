// lheap01 · The Path to the Root
#include "gym.hpp"

vector<int> path_to_root(const vector<int>& h, int i) {
    vector<int> path;
    while (true) {
        path.push_back(h[i]);  // note the value at index i
        // 1. Stop climbing when index i is the root.
        // >>> SOLUTION
        if (i == 0) break;
        // <<< SOLUTION
        // 2. Move i to the index of its parent.
        // >>> SOLUTION
        i = (i - 1) / 2;
        // <<< SOLUTION
    }
    return path;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, one step per level: at most 20 values for a million items.
// * Division of int rounds towards zero, so for the root the formula gives (0 - 1) / 2 == 0 and not -1 as in Python.
//   Without the stop the loop would stay at the root for ever and fill the memory.
// * With `size_t i` the same formula is wrong in another way: 0 - 1 is the largest number of the type, and half of it
//   is an index far outside the vector.
// * This is the path that push_heap walks. It takes a range whose last element is new, and moves that element up.
// * i is a copy of the caller's value, so changing it is fine. h is a const reference: a copy of the heap would cost
//   O(n), more than the whole walk.
// <<< HIDE
