// lhash03 · Count the Pairs of Equal Values
#include "gym.hpp"

long long equal_pairs(const vector<int>& nums) {
    long long pairs = 0;
    for (int j = 0; j < ssize(nums); ++j)
        for (int i = 0; i < j; ++i)
            if (nums[i] == nums[j]) ++pairs;
    return pairs;
}
