// alg75 · Partition Equal Subset Sum
#include "gym.hpp"

bool can_partition(const vector<int>& nums) {
    // >>> SOLUTION
    int total = accumulate(nums.begin(), nums.end(), 0);
    if (total % 2 != 0) return false;  // two equal halves need an even total
    int target = total / 2;
    vector<bool> reach(target + 1);  // reach[s]: some subset of the numbers seen so far sums to s
    reach[0] = true;                 // the empty subset
    for (int x : nums)
        for (int s = target; s >= x; --s)  // downwards: reach[s - x] is still the value from before x
            if (reach[s - x]) reach[s] = true;
    return reach[target];
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * S) time, O(S) space, with S = half of the total.
// * bitset does 64 sums per step: bitset<10001> bits; bits[0] = 1; for (int x : nums) bits |= bits << x; then ask
//   bits[target]. Its size must be known at compile time: here 200 * 100 / 2 + 1.
// * The third argument of accumulate decides the type of the sum. With 0 it is an int, also for a vector<long long>.
// * vector<bool> uses one bit per value, but reading a bit needs a shift and a mask. vector<char> takes eight times
//   the memory and is often faster.
// * Keep s signed. With size_t, `s >= x` compares signed with unsigned, and `s >= 0` is always true.
// <<< HIDE
