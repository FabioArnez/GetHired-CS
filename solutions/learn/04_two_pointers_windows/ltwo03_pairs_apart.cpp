// ltwo03 · Pairs a Fixed Distance Apart, Each Once
//
// A pair of values `[x, y]` is a `pair<int, int>` here.
#include "gym.hpp"

vector<pair<int, int>> pairs_apart(const vector<int>& nums, int d) {
    vector<pair<int, int>> out;
    int i = 0, j = 1;  // both start on the left: i stands on the smaller value of a pair, j on the larger
    while (j < ssize(nums)) {
        int diff = nums[j] - nums[i];  // 1. look at the current pair
        if (diff < d) {
            // 2. too close together. Who leaves? The one whose difference can only get smaller with the
            //    partners that are left for it. Move its pointer one step to the right.
            // >>> SOLUTION
            ++j;  // every i still to come is at least as large, so nums[j] can never be d away
            // <<< SOLUTION
        } else if (diff > d) {
            // 2. too far apart. Ask again: whose difference can only get larger from here on?
            // >>> SOLUTION
            ++i;  // every j still to come is at least as large, so nums[i] can never be d away
            // <<< SOLUTION
        } else {
            out.push_back({nums[i], nums[j]});  // a match: report it, and both values leave
            ++i;
            ++j;
            // 3. skip equal neighbours: step past the copies of the value that j stood on a moment ago.
            // >>> SOLUTION
            while (j < ssize(nums) && nums[j] == nums[j - 1]) ++j;
            // <<< SOLUTION
        }
    }
    return out;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space besides the output. Both pointers only move to the right.
// * The order of the two tests matters: && stops at the first false, so nums[j] is read only when j is inside. The
//   other order reads one place behind the vector, which often seems to work and is undefined behaviour.
// * j < nums.size() compares a signed with an unsigned number. It works for j >= 0, but the compiler warns, and with
//   j == -1 it would be false. ssize(nums) is signed.
// * nums[j] - nums[i] can overflow if the values may use the whole range of int: subtract as long long then.
// <<< HIDE
