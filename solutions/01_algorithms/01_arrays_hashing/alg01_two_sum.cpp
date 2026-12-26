// alg01 · Two Sum
//
// Values and target need 64 bits, so they are `long long`. The answer is `{i, j}`.
#include "gym.hpp"

vector<int> two_sum(const vector<long long>& nums, long long target) {
    // >>> SOLUTION
    unordered_map<long long, int> seen;  // value -> index where we saw it
    for (int j = 0; j < ssize(nums); ++j) {
        if (auto it = seen.find(target - nums[j]); it != seen.end()) return {it->second, j};
        seen[nums[j]] = j;  // store after the check, so an element never pairs with itself
    }
    throw invalid_argument("no pair sums to target");
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * Use find, not seen[target - x]: operator[] inserts a missing key, which would then look like index 0.
// * `target - nums[j]` in int overflows for large values, and signed overflow is undefined behaviour.
// * unordered_map is a hash table (O(1) on average); map is a balanced tree (O(log n), keys in order).
// * seen.reserve(nums.size()) avoids rehashing and is worth mentioning.
// * ssize(nums) is the signed size (C++20): comparing an int with nums.size() mixes signed and unsigned.
// <<< HIDE
