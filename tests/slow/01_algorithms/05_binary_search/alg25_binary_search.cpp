// alg25 · Binary Search
#include "gym.hpp"

int search(const vector<int>& nums, int target) {
    for (int i = 0; i < ssize(nums); ++i)
        if (nums[i] == target) return i;
    return -1;
}
