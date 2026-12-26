// lwin03 · Longest Stretch With At Most k Zeros
#include "gym.hpp"

int longest_few_zeros(const vector<int>& nums, int k) {
    int best = 0;
    for (int left = 0; left < ssize(nums); ++left) {
        int zeros = 0;
        for (int right = left; right < ssize(nums); ++right) {
            if (nums[right] == 0) ++zeros;
            if (zeros > k) break;
            best = max(best, right - left + 1);
        }
    }
    return best;
}
