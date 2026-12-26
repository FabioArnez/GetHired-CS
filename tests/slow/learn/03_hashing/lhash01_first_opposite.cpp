// lhash01 · First Value Whose Opposite Came Earlier
#include "gym.hpp"

optional<int> first_opposite(const vector<int>& nums) {
    for (int j = 0; j < ssize(nums); ++j)
        for (int i = 0; i < j; ++i)
            if (nums[i] == -nums[j]) return nums[j];
    return nullopt;
}
