// ltwo02 · Count the Pairs Within a Limit
#include "gym.hpp"

long long count_pairs_within(const vector<int>& nums, int limit) {
    long long count = 0;
    for (int i = 0; i < ssize(nums); ++i)
        for (int j = i + 1; j < ssize(nums); ++j)
            if (nums[i] + nums[j] <= limit) ++count;
    return count;
}
