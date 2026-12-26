// alg10 · Two Sum on a Sorted Array
#include "gym.hpp"

vector<int> two_sum_sorted(const vector<long long>& nums, long long target) {
    for (int i = 0; i < ssize(nums); ++i)
        for (int j = i + 1; j < ssize(nums); ++j)
            if (nums[i] + nums[j] == target) return {i, j};
    return {};
}
