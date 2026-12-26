// lrec04 · Plus or Minus
#include "gym.hpp"

// >>> HIDE
// The promise: the number of ways to sign nums[i], nums[i + 1], ... so that they add up to `target`.
int ways_from(const vector<int>& nums, int i, int target) {
    if (i == ssize(nums)) return target == 0 ? 1 : 0;       // base case: a leaf that hit the target is one way
    int plus = ways_from(nums, i + 1, target - nums[i]);   // choice 1: + nums[i], the rest makes up the difference
    int minus = ways_from(nums, i + 1, target + nums[i]);  // choice 2: - nums[i]
    return plus + minus;                                   // one step: the ways of both branches
}

// <<< HIDE
int count_sign_ways(const vector<int>& nums, int target) {
    // >>> SOLUTION
    return ways_from(nums, 0, target);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(2^n) time for 2^(n+1) - 1 calls, O(n) stack. With n <= 16 that is 131 071 calls.
// * A lambda cannot call itself by its name. The usual way is
//   `function<int(int, int)> go = [&](int i, int left) {...};`, which adds an indirect call each time. C++23 has
//   `[&](this auto&& self, ...)`. A plain function is the simplest.
// * nums goes down as a const reference. By value, each of the 131 071 calls would copy it.
// * There are 2^n rows of signs, and a target of 0 with n zeros counts them all. From n = 31 on, the count needs a
//   long long.
// * To remember the answers per (i, target), a vector indexed by target + sum(nums) is faster than a map: the target
//   can be negative, so shift it.
// <<< HIDE
