// lhash06 · Shortest Stretch That Adds Up to a Target
#include "gym.hpp"

optional<int> shortest_stretch(const vector<int>& nums, int target) {
    optional<int> best;
    for (int i = 0; i < ssize(nums); ++i) {
        long long total = 0;
        for (int j = i; j < ssize(nums); ++j) {
            total += nums[j];
            if (total == target && (!best || j - i + 1 < *best)) best = j - i + 1;
        }
    }
    return best;
}
