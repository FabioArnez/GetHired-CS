// alg28 · Minimum of a Rotated Sorted Array
#include "gym.hpp"

int find_min(const vector<int>& nums) {
    return *min_element(nums.begin(), nums.end());
}
