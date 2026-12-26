// lhash02 · A Value and Its Double
//
// `None` is `nullopt` here, and a pair of positions is `vector<int>{i, j}`.
// The values lie between -10^9 and 10^9.
#include "gym.hpp"

optional<vector<int>> value_and_double(const vector<int>& nums) {
    // >>> SOLUTION
    unordered_map<int, int> where;  // value -> a position where it was seen
    for (int j = 0; j < ssize(nums); ++j) {
        int x = nums[j];
        if (auto it = where.find(2 * x); it != where.end()) return vector{it->second, j};
        if (x % 2 == 0) {
            if (auto it = where.find(x / 2); it != where.end()) return vector{it->second, j};
        }
        where[x] = j;  // after the questions, so a single 0 never pairs with itself
    }
    return nullopt;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * find answers both questions at once: is the key there, and what is stored with it? where[2 * x] would insert the
//   key with the position 0 when it is missing.
// * `if (auto it = ...; condition)` keeps `it` inside the if, so the name can be used again.
// * 2 * x fits in an int up to about 1.07 * 10^9. Without that limit, use long long for the key.
// * x / 2 rounds towards zero: 7 / 2 is 3 and -7 / 2 is -3. The test for even numbers makes that harmless.
// <<< HIDE
