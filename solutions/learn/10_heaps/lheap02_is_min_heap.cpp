// lheap02 · Is This List a Heap?
//
// Do not use `is_heap` or `is_heap_until`.
#include "gym.hpp"

bool is_min_heap(const vector<int>& h) {
    // >>> SOLUTION
    for (int i = 1; i < ssize(h); ++i) {  // every item but the root has exactly one parent
        if (h[i] < h[(i - 1) / 2]) return false;
    }
    return true;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * The library: is_heap(h.begin(), h.end(), greater<>{}). Without greater<> it asks for a MAX-heap, because all heap
//   functions of the standard library build max-heaps unless they get another comparison.
// * is_heap_until returns the position of the first item that breaks the rule, which is what a test of your own heap
//   wants to print.
// * Looking down from the parents, the last loop index is size() / 2 - 1. With an unsigned size() and an empty vector
//   the subtraction wraps around. Looking up from the children has no such trap.
// * `i < h.size()` compares int with an unsigned type and gives a warning. ssize(h) is signed.
// <<< HIDE
