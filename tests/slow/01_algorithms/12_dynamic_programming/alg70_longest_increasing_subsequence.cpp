// alg70 · Longest Increasing Subsequence
#include "gym.hpp"

int lis_length_dp(const vector<long long>& nums) {
    vector<int> length(nums.size(), 1);
    int best = 0;
    for (size_t i = 0; i < nums.size(); ++i) {
        for (size_t j = 0; j < i; ++j)
            if (nums[j] < nums[i]) length[i] = max(length[i], length[j] + 1);
        best = max(best, length[i]);
    }
    return best;
}

int lis_length_fast(const vector<long long>& nums) { return lis_length_dp(nums); }
