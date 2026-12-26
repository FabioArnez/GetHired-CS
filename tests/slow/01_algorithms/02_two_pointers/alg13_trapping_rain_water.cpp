// alg13 · Trapping Rain Water
#include "gym.hpp"

long long trap(const vector<int>& heights) {
    long long water = 0;
    for (auto it = heights.begin(); it != heights.end(); ++it) {
        int left = *max_element(heights.begin(), it + 1);
        int right = *max_element(it, heights.end());
        water += min(left, right) - *it;
    }
    return water;
}
