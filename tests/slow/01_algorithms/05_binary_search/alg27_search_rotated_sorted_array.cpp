// alg27 · Search in a Rotated Sorted Array
#include "gym.hpp"

int search_rotated(const vector<int>& nums, int target) {
    auto it = find(nums.begin(), nums.end(), target);
    return it == nums.end() ? -1 : it - nums.begin();
}
