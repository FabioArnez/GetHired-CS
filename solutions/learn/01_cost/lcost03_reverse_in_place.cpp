// lcost03 · Reverse a List In Place
//
// The function returns nothing: `vector<int>&` is the caller's own vector, so your changes stay.
// `reverse` from the library would do the whole exercise. Write the steps yourself.
#include "gym.hpp"

void reverse_in_place(vector<int>& nums) {
    int i = 0;  // 1. one index at each end of the vector
    int j = ssize(nums) - 1;
    while (i < j) {  // 2. until the two indices meet
        // 3. swap the items at i and j. No new vector: two items change places.
        // >>> SOLUTION
        swap(nums[i], nums[j]);
        // <<< SOLUTION
        // 4. move both indices one place towards the middle.
        // >>> SOLUTION
        ++i;
        --j;
        // <<< SOLUTION
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time (n / 2 swaps), O(1) extra space.
// * swap takes references. swap(nums[i], nums[j]) therefore changes the two elements, not copies of them.
// * ssize gives a signed number: for an empty vector j is -1 and the loop does not run. With size_t j the same line
//   gives a huge number, and nums[j] would be far outside the vector.
// * With `vector<int> nums` (no &) the function would reverse a copy, and the caller would see no change.
// * The library: reverse(nums.begin(), nums.end()). vector<int>(nums.rbegin(), nums.rend()) is a reversed copy, O(n)
//   extra space.
// <<< HIDE
