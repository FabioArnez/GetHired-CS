// alg06 · Product of Array Except Self
//
// In the tests, the product of any part of `nums` fits in an `int`, and so does the product of all of them.
#include "gym.hpp"

vector<int> product_except_self(const vector<int>& nums) {
    // >>> SOLUTION
    int n = nums.size();
    vector<int> out(n);
    int prefix = 1;
    for (int i = 0; i < n; ++i) {
        out[i] = prefix;  // product of nums[0 .. i-1]
        prefix *= nums[i];
    }
    int suffix = 1;
    for (int i = n - 1; i >= 0; --i) {
        out[i] *= suffix;  // times product of nums[i+1 .. n-1]
        suffix *= nums[i];
    }
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space besides the output.
// * Ask how large the products can get: 30^7 already exceeds an int, and signed overflow is undefined behaviour. The
//   last `prefix *= nums[i]` computes the product of all numbers, so it can overflow although every answer fits.
// * `for (size_t i = n - 1; i >= 0; --i)` never ends: an unsigned number is always >= 0. Count down with an int.
// * Returning `out` by value costs nothing: the vector is moved, or built in place at the caller. Do not write
//   std::move in the return statement, it prevents the second.
// * The first loop is exclusive_scan(nums.begin(), nums.end(), out.begin(), 1, multiplies<>()) from <numeric>.
// <<< HIDE
