// alg08 · Subarray Sum Equals K
#include "gym.hpp"

int subarray_sum(const vector<int>& nums, int k) {
    int count = 0;
    for (size_t i = 0; i < nums.size(); ++i) {
        int sum = 0;
        for (size_t j = i; j < nums.size(); ++j) {
            sum += nums[j];
            count += sum == k;
        }
    }
    return count;
}
