// alg76 · Maximum Subarray (Kadane)
#include "gym.hpp"

int max_subarray(const vector<int>& nums) {
    int best = nums[0];
    for (int i = 0; i < ssize(nums); ++i) {
        int sum = 0;
        for (int j = i; j < ssize(nums); ++j) {
            sum += nums[j];
            best = max(best, sum);
        }
    }
    return best;
}
