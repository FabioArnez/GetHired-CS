// lhash06 · Shortest Stretch That Adds Up to a Target
//
// `None` is `nullopt` here. The values and the target lie between -10^9 and 10^9.
#include "gym.hpp"

optional<int> shortest_stretch(const vector<int>& nums, int target) {
    // >>> SOLUTION
    unordered_map<long long, int> where{{0, 0}};  // running total -> the latest count of values read that gave it
    long long total = 0;
    optional<int> best;
    for (int j = 1; j <= ssize(nums); ++j) {  // j = how many values have been read
        total += nums[j - 1];
        // ask first: the nearest earlier place with the total we need
        if (auto it = where.find(total - target); it != where.end()) {
            int length = j - it->second;
            if (!best || length < *best) best = length;
        }
        where[total] = j;  // then remember, overwriting: a later place gives a shorter stretch
    }
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * 10^5 values of up to 10^9 add up to 10^14. The total and the keys of the map are long long: a map with int keys
//   would cut the total off without a word and find stretches that do not exist.
// * where[total] = j overwrites, which is wanted here. insert and emplace do nothing when the key exists: they are the
//   tool for the longest stretch, where the first place must stay.
// * where[total - target] would insert the missing total with the place 0, and 0 looks like a real place.
// * An empty optional compares as smaller than every number, so `length < best` alone would never store anything.
// <<< HIDE
