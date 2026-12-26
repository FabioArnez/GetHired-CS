// alg18 · Sliding Window Maximum
#include "gym.hpp"

vector<int> max_sliding_window(const vector<int>& nums, int k) {
    vector<int> out;
    for (int i = 0; i + k <= ssize(nums); ++i) out.push_back(*max_element(nums.begin() + i, nums.begin() + i + k));
    return out;
}
