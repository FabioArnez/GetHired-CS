// lhash01 · First Value Whose Opposite Came Earlier
//
// `None` is `nullopt` here: the function returns an `optional<int>`, and `return x;` works as usual.
#include "gym.hpp"

optional<int> first_opposite(const vector<int>& nums) {
    unordered_set<int> seen;  // 1. create the memory
    for (int x : nums) {      // 2. walk the input once
        // 3. ask the memory first: was the opposite of x seen earlier? If so, return x.
        // >>> SOLUTION
        if (seen.contains(-x)) return x;
        // <<< SOLUTION
        // 4. then remember the current value.
        // >>> SOLUTION
        seen.insert(x);
        // <<< SOLUTION
    }
    return nullopt;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * contains exists since C++20. Older code writes seen.count(-x) or seen.find(-x) != seen.end().
// * -x overflows for one int only, INT_MIN: it has no opposite.
// * seen.reserve(nums.size()) avoids that the table grows several times. It does not change the complexity.
// <<< HIDE
