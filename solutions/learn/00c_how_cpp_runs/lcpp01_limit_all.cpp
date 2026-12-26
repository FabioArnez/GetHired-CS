// lcpp01 · Limit Every Value
//
// `vector<int>&` is the caller's vector itself: what you change here, the caller sees.
#include "gym.hpp"

void limit_all(vector<int>& nums, int top) {
    // Write the loop: which type must its variable have, so that the vector changes?
    // >>> SOLUTION
    for (int& x : nums) {
        if (x > top) x = top;
    }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * With `for (int x : nums)` the loop changes copies, and the vector stays as it was. No compiler warns about it.
// * `x = min(x, top);` says the same in one step. Both arguments of min must have the same type.
// * `for (auto& x : nums)` works for any element type.
// <<< HIDE
