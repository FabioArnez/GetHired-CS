// alg26 · First and Last Position of a Target
#include "gym.hpp"

vector<int> search_range(const vector<int>& nums, int target) {
    int first = -1, last = -1;
    for (int i = 0; i < ssize(nums); ++i) {
        if (nums[i] == target) {
            if (first < 0) first = i;
            last = i;
        }
    }
    return {first, last};
}
