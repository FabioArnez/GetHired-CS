// lwin04 · Shortest Stretch With k Different Values
#include "gym.hpp"

int shortest_k_different(const vector<int>& nums, int k) {
    int best = INT_MAX;
    for (int left = 0; left < ssize(nums); ++left) {
        unordered_set<int> window;
        for (int right = left; right < ssize(nums); ++right) {
            window.insert(nums[right]);
            if (ssize(window) == k) {
                best = min(best, right - left + 1);
                break;
            }
        }
    }
    return best == INT_MAX ? 0 : best;
}
