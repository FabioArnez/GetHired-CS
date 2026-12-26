// lwin04 · Shortest Stretch With k Different Values
#include "gym.hpp"

int shortest_k_different(const vector<int>& nums, int k) {
    // >>> SOLUTION
    unordered_map<int, int> counts;  // the window state: value -> copies inside nums[left..right]
    int left = 0;
    int best = INT_MAX;  // longer than any stretch, so it means "nothing found yet"
    for (int right = 0; right < ssize(nums); ++right) {
        ++counts[nums[right]];         // 1. grow
        while (ssize(counts) >= k) {   // 2. while the window is valid:
            best = min(best, right - left + 1);  // record it,
            auto it = counts.find(nums[left]);   // then shrink
            if (--it->second == 0) counts.erase(it);  // or size() would count a value that has left
            ++left;
        }
    }
    return best == INT_MAX ? 0 : best;  // INT_MAX: no window was ever valid
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average. Space: one key per different value in the window.
// * find, then --it->second, then erase(it) is one lookup. counts[x] followed by counts.erase(x) is two.
// * counts.size() counts keys, not copies, and a key with the count 0 is still a key. Without erase the loop would not
//   stop, and left would run out of the vector.
// * INT_MAX is a safe start for a minimum as long as nobody adds to it: INT_MAX + 1 is undefined behaviour.
// * When the values are small, for example letters, a vector<int> of counts and a separate number of different values
//   are faster than a map.
// <<< HIDE
