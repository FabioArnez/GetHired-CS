// alg77 · Jump Game
#include "gym.hpp"

bool can_jump(const vector<int>& nums) {
    // >>> SOLUTION
    int reach = 0;  // every index in [0, reach] can be reached, and nothing beyond it so far
    for (int i = 0; i < ssize(nums) && i <= reach; ++i) reach = max(reach, i + nums[i]);
    return reach >= ssize(nums) - 1;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * nums.size() - 1 is unsigned: for an empty vector it is a huge number, not -1. ssize avoids that.
// * i + nums[i] is at most 2 * 10^5 here. If the values could be near INT_MAX, the sum would overflow: cap it with
//   min(nums[i], n - 1 - i) before adding.
// * i <= reach in the loop condition ends the loop at the first gap. After it, one comparison gives the answer.
// * If you mark every reachable index instead, a vector<bool> of n bits is small, but the marking is the slow part.
// <<< HIDE
