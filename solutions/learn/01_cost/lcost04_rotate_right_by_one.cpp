// lcost04 · Rotate Right by One, In Place
//
// The function returns nothing: `vector<int>&` is the caller's own vector, so your changes stay.
// Where the problem says slice, think of a second vector: one test reads your code and refuses it, and it also refuses
// `rotate` from the library.
#include "gym.hpp"

void rotate_right_one(vector<int>& nums) {
    // >>> SOLUTION
    if (nums.empty()) return;  // an empty vector has no last item to save
    int last = nums.back();    // the one value that would be lost: keep it in a variable (O(1) extra space)
    for (int i = ssize(nums) - 1; i > 0; --i) {  // from the right, so every item is copied before it is overwritten
        nums[i] = nums[i - 1];
    }
    nums[0] = last;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * back() on an empty vector is undefined behaviour, not an exception. That is why the check comes first.
// * With `size_t i` a loop that runs down to and including 0 (i >= 0) never ends, because i cannot become negative.
// * insert(nums.begin(), nums.back()) and then pop_back() looks like O(1) extra space. But when the vector is full, the
//   insert moves everything to a larger block, and for that moment both blocks exist: O(n).
// * The library: rotate(nums.begin(), nums.end() - 1, nums.end()). It works in place, and its second argument is the
//   element that comes first afterwards. It rotates by any number of places in O(n).
// <<< HIDE
