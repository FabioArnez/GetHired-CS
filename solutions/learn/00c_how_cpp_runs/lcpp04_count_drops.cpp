// lcpp04 · Count the Drops
#include "gym.hpp"

int count_drops(const vector<int>& nums) {
    // >>> SOLUTION
    int drops = 0;
    for (size_t i = 0; i + 1 < nums.size(); ++i) {  // not i < nums.size() - 1: size() is unsigned
        if (nums[i] > nums[i + 1]) ++drops;
    }
    return drops;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * For an empty vector, nums.size() - 1 is 18446744073709551615, and the loop would read far outside the vector.
// * Other safe forms: start at i = 1 and compare with nums[i - 1], or use ssize(nums) - 1, which is signed.
// * `const vector<int>&` promises that the function only reads, and avoids the copy.
// <<< HIDE
