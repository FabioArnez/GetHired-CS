// lbs04 · The k-th Missing Number
#include "gym.hpp"

int kth_missing(const vector<int>& nums, int k) {
    for (int i = 0; i < ssize(nums); ++i)
        if (nums[i] - (i + 1) >= k) return k + i;
    return k + ssize(nums);
}
