// lhash02 · A Value and Its Double
#include "gym.hpp"

optional<vector<int>> value_and_double(const vector<int>& nums) {
    for (int j = 0; j < ssize(nums); ++j)
        for (int i = 0; i < j; ++i)
            if (nums[i] == 2 * nums[j] || nums[j] == 2 * nums[i]) return vector{i, j};
    return nullopt;
}
