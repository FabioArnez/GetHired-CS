// lwin02 · Largest Sum of k Different Values in a Row
#include "gym.hpp"

optional<long long> best_all_different(const vector<int>& nums, int k) {
    optional<long long> best;
    for (int s = 0; s + k <= ssize(nums); ++s) {
        unordered_set<int> window(nums.begin() + s, nums.begin() + s + k);
        if (ssize(window) < k) continue;
        long long total = accumulate(nums.begin() + s, nums.begin() + s + k, 0LL);
        if (!best || total > *best) best = total;
    }
    return best;
}
