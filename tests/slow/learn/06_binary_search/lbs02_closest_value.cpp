// lbs02 · Closest Value in a Sorted List
#include "gym.hpp"

int closest_value(const vector<int>& nums, int x) {
    int best = nums[0];
    for (int v : nums)
        if (abs(0LL + v - x) < abs(0LL + best - x)) best = v;
    return best;
}
